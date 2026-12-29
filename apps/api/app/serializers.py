from datetime import datetime
from .models import User, Project, Asset, ProjectFile, Revision, Comment, Organization, DesignVariation


def iso(value):
    return value.isoformat() + "Z" if isinstance(value, datetime) and value.tzinfo is None else value.isoformat() if isinstance(value, datetime) else value


def user_out(user: User) -> dict:
    return {"id": user.id, "email": user.email, "username": user.username,
            "display_name": user.display_name, "bio": user.bio, "role": user.role,
            "storage_used_bytes": user.storage_used_bytes, "storage_quota_bytes": user.storage_quota_bytes,
            "created_at": iso(user.created_at)}


def public_user_out(user: User) -> dict:
    data = user_out(user)
    data.pop("email", None)
    data.pop("storage_used_bytes", None)
    data.pop("storage_quota_bytes", None)
    return data


def project_out(project: Project, owner: User | None = None, file_count: int | None = None) -> dict:
    return {"id": project.id, "name": project.name, "slug": project.slug,
            "description": project.description, "category": project.category,
            "tags": project.tags or [], "visibility": project.visibility,
            "license": project.license, "archived": project.archived,
            "org_id": project.org_id, "owner_id": project.owner_id,
            "owner": public_user_out(owner) if owner else None,
            "manifest": project.manifest or {}, "file_count": file_count,
            "created_at": iso(project.created_at), "updated_at": iso(project.updated_at)}


def asset_out(asset: Asset) -> dict:
    return {"id": asset.id, "sha256": asset.sha256, "filename": asset.filename,
            "mime": asset.mime, "size": asset.size, "created_at": iso(asset.created_at)}


def file_out(file: ProjectFile, asset: Asset) -> dict:
    # A content hash can be reused under different native filenames; preserve the
    # project-specific path as the public/download name rather than the first uploader's name.
    filename = file.path.rstrip("/").rsplit("/", 1)[-1] or asset.filename
    asset_data = asset_out(asset)
    asset_data["filename"] = filename
    return {"id": file.id, "path": file.path, "asset": asset_data,
            "revision_id": file.revision_id, "uploaded_by": file.uploaded_by,
            "created_at": iso(file.created_at)}


def revision_out(revision: Revision, author: User | None = None) -> dict:
    return {"id": revision.id, "project_id": revision.project_id,
            "author": public_user_out(author) if author else None,
            "message": revision.message, "parent_id": revision.parent_id,
            "snapshot": revision.snapshot or {}, "created_at": iso(revision.created_at)}


def comment_out(comment: Comment, author: User | None = None) -> dict:
    return {"id": comment.id, "project_id": comment.project_id, "body": comment.body,
            "file_id": comment.file_id, "author": public_user_out(author) if author else None,
            "created_at": iso(comment.created_at)}


def organization_out(org: Organization) -> dict:
    return {"id": org.id, "name": org.name, "slug": org.slug, "description": org.description,
            "owner_id": org.owner_id, "created_at": iso(org.created_at)}


def variation_out(variation: DesignVariation) -> dict:
    return {"id": variation.id, "project_id": variation.project_id, "name": variation.name,
            "description": variation.description, "revision_id": variation.revision_id,
            "created_at": iso(variation.created_at)}
