"""Create a deterministic, local-only demonstration workspace.
Run with: cd apps/api && python -m app.seed
"""
from sqlalchemy.orm import Session
from .db import SessionLocal, Base, engine
from .models import User, Project, Asset, ProjectFile, Revision, Comment, Organization, OrgMember
from .auth import hash_pw
from .storage import storage
from .permissions import audit

Base.metadata.create_all(bind=engine)

def seed():
    db: Session = SessionLocal()
    try:
        if db.query(User).filter(User.username == "horizon_demo").first():
            print("Demo workspace already exists; use the UI to explore it.")
            return
        user = User(email="demo@horizon.local", username="horizon_demo", display_name="Horizon Demo Engineer",
                    hashed_password=hash_pw("horizon-demo"), bio="Local demonstration workspace. No external services required.")
        db.add(user); db.flush()
        org = Organization(name="Horizon Engineering Lab", slug="horizon-lab", description="Local sample organization", owner_id=user.id)
        db.add(org); db.flush(); db.add(OrgMember(org_id=org.id, user_id=user.id, role="owner"))
        project = Project(owner_id=user.id, org_id=org.id, name="Optical Mount Prototype",
                          slug="optical-mount-prototype", description="A small optical mount assembly demonstrating native assets, revisions, and engineering documentation.",
                          category="mechanical", tags=["optics", "prototype", "3d-print"], visibility="public", license="CC BY 4.0",
                          manifest={"schema_version": "1.0", "units": "mm", "components": [{"name": "mount_base", "material": "Aluminum 6061"}]})
        db.add(project); db.flush()
        data = b"solid horizon_mount\n  facet normal 0 0 1\n    outer loop\n      vertex 0 0 0\n      vertex 10 0 0\n      vertex 0 10 0\n    endloop\n  endfacet\nendsolid horizon_mount\n"
        sha, path = storage.put(data)
        asset = Asset(sha256=sha, filename="mount_base.stl", mime="model/stl", size=len(data), storage_path=path)
        db.add(asset); db.flush()
        file = ProjectFile(project_id=project.id, asset_id=asset.id, path="/models/mount_base.stl", uploaded_by=user.id)
        db.add(file)
        user.storage_used_bytes += len(data)
        snapshot = {"manifest": project.manifest, "files": [{"path": file.path, "asset_id": asset.id, "sha256": sha, "filename": asset.filename, "size": asset.size}]}
        revision = Revision(project_id=project.id, author_id=user.id, message="Initial optical mount prototype", snapshot=snapshot)
        db.add(revision); db.flush(); file.revision_id = revision.id
        db.add(Comment(project_id=project.id, author_id=user.id, body="Welcome to Horizon. Upload a model or create a revision from the project workspace."))
        audit(db, user, "project.created", project.name)
        db.commit()
        print(f"Demo user: horizon_demo / horizon-demo\nDemo project: {project.name} (id {project.id})")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
