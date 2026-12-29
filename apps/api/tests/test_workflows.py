from app.db import SessionLocal
from app.models import Asset
from .conftest import register


def create_project(client, headers, name, visibility="private"):
    response = client.post("/api/projects", headers=headers, json={
        "name": name, "description": "Acceptance test project", "category": "mechanical",
        "visibility": visibility, "tags": ["test"], "manifest": {"schema_version": "1.0", "components": []},
    })
    assert response.status_code == 201, response.text
    return response.json()


def upload(client, project_id, headers, filename="base.stl", data=b"solid test\nendsolid test\n", path="/models"):
    return client.post(f"/api/projects/{project_id}/files", headers=headers, data={"path": path},
                       files={"file": (filename, data, "application/octet-stream")})


def test_authentication_and_profile(client):
    token, headers = register(client, "auth_user")
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["username"] == "auth_user"
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/login", json={"username": "auth_user", "password": "wrong-password"}).status_code == 401
    updated = client.put("/api/users/me", headers=headers, json={"display_name": "Auth User", "bio": "Controls and mechanisms"})
    assert updated.status_code == 200
    assert updated.json()["bio"] == "Controls and mechanisms"
    public = client.get("/api/users/auth_user")
    assert public.status_code == 200
    assert "email" not in public.json()
    assert token


def test_private_project_and_asset_isolation(client):
    _, owner = register(client, "project_owner")
    _, outsider = register(client, "project_outsider")
    private = create_project(client, owner, "Private transmission assembly")
    public = create_project(client, owner, "Public sensor interface", "public")
    uploaded = upload(client, private["id"], owner)
    assert uploaded.status_code == 201, uploaded.text
    file_id = uploaded.json()["id"]
    assert client.get(f"/api/projects/{private['id']}").status_code == 404
    assert client.get(f"/api/projects/{private['id']}", headers=outsider).status_code == 404
    assert client.get(f"/api/projects/{private['id']}/files/{file_id}/download").status_code == 404
    assert client.get(f"/api/projects/{private['id']}/files/{file_id}/download", headers=outsider).status_code == 404
    visible = client.get("/api/projects", headers=outsider).json()
    assert public["id"] in {project["id"] for project in visible}
    assert private["id"] not in {project["id"] for project in visible}
    downloaded = client.get(f"/api/projects/{private['id']}/files/{file_id}/download", headers=owner)
    assert downloaded.status_code == 200
    assert downloaded.content == b"solid test\nendsolid test\n"
    assert client.get(f"/api/assets/{uploaded.json()['asset']['sha256']}").status_code == 404


def test_content_addressing_deduplicates_and_records_revisions(client):
    _, headers = register(client, "dedup_owner")
    first = create_project(client, headers, "Dedup project one")
    second = create_project(client, headers, "Dedup project two")
    one = upload(client, first["id"], headers, data=b"same native bytes")
    two = upload(client, second["id"], headers, data=b"same native bytes")
    assert one.status_code == two.status_code == 201
    assert one.json()["asset"]["sha256"] == two.json()["asset"]["sha256"]
    db = SessionLocal()
    try:
        assert db.query(Asset).filter(Asset.sha256 == one.json()["asset"]["sha256"]).count() == 1
    finally:
        db.close()
    detail = client.get(f"/api/projects/{first['id']}", headers=headers).json()
    assert len(detail["revisions"]) == 2
    assert detail["revisions"][0]["message"].startswith("Uploaded")
    checkpoint = client.post(f"/api/projects/{first['id']}/revisions", headers=headers, json={"message": "Accepted checkpoint"})
    assert checkpoint.status_code == 201
    assert checkpoint.json()["parent_id"] == detail["revisions"][0]["id"]


def test_collaboration_proposals_variations_and_follows(client):
    _, owner = register(client, "team_owner")
    _, editor = register(client, "team_editor")
    project = create_project(client, owner, "Collaborative robot gripper")
    added = client.post(f"/api/projects/{project['id']}/collaborators", headers=owner,
                        json={"username": "team_editor", "role": "editor"})
    assert added.status_code == 201, added.text
    assert upload(client, project["id"], editor, filename="gripper.obj", data=b"v 0 0 0\n").status_code == 201
    comment = client.post(f"/api/projects/{project['id']}/comments", headers=editor, json={"body": "Check the finger clearance."})
    assert comment.status_code == 201
    proposal = client.post(f"/api/projects/{project['id']}/proposals", headers=editor,
                           json={"title": "Increase finger clearance", "description": "Add 2 mm at the tip."})
    assert proposal.status_code == 201
    approved = client.patch(f"/api/projects/{project['id']}/proposals/{proposal.json()['id']}", headers=owner,
                            json={"status": "approved"})
    assert approved.status_code == 200
    variation = client.post(f"/api/projects/{project['id']}/variations", headers=editor,
                            json={"name": "Long finger variant", "description": "Alternative grasp geometry"})
    assert variation.status_code == 201
    forbidden = client.post(f"/api/projects/{project['id']}/collaborators", headers=editor,
                            json={"username": "team_editor", "role": "viewer"})
    assert forbidden.status_code == 403
    followed = client.post("/api/users/team_owner/follow", headers=editor)
    assert followed.status_code == 201
    profile = client.get("/api/users/team_owner", headers=editor).json()
    assert profile["is_following"] is True
    assert client.delete("/api/users/team_owner/follow", headers=editor).status_code == 200


def test_upload_validation_and_organization_workspace(client):
    _, owner = register(client, "validation_owner")
    project = create_project(client, owner, "Validated upload project")
    assert upload(client, project["id"], owner, filename="payload.exe", data=b"not executable").status_code == 415
    assert upload(client, project["id"], owner, filename="notes.unsupported", data=b"data").status_code == 415
    assert upload(client, project["id"], owner, filename="safe.txt", data=b"text", path="/../escape").status_code == 400
    native = client.post(f"/api/projects/{project['id']}/files", headers=owner, data={"path": "/models"},
                         files={"file": ("native.fcstd", b"native bytes", "text/html")})
    assert native.status_code == 201, native.text
    native_download = client.get(f"/api/projects/{project['id']}/files/{native.json()['id']}/download?inline=true", headers=owner)
    assert native_download.headers["content-type"].startswith("application/octet-stream")
    assert "attachment" in native_download.headers["content-disposition"]
    org = client.post("/api/organizations", headers=owner, json={"name": "Validation Lab", "slug": "validation-lab", "description": "Test workspace"})
    assert org.status_code == 201, org.text
    org_project = client.post("/api/projects", headers=owner, json={"name": "Org project", "org_id": org.json()["id"], "visibility": "private"})
    assert org_project.status_code == 201, org_project.text
    detail = client.get(f"/api/organizations/validation-lab", headers=owner).json()
    assert detail["members"][0]["membership_role"] == "owner"
    assert detail["projects"][0]["id"] == org_project.json()["id"]
    report = client.post("/api/reports", headers=owner, json={"project_id": project["id"], "reason": "Acceptance test report"})
    assert report.status_code == 201
