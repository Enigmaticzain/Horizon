from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=8, max_length=256)
    display_name: str = Field(default="", max_length=128)
    @field_validator("username")
    @classmethod
    def valid_username(cls, value: str) -> str:
        value = value.strip().lower()
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Use letters, numbers, underscores, or hyphens")
        return value

class LoginRequest(BaseModel):
    username: str
    password: str

class ProfileUpdate(BaseModel):
    display_name: Optional[str] = Field(default=None, max_length=128)
    bio: Optional[str] = Field(default=None, max_length=2000)

class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=128)
    slug: str = Field(min_length=2, max_length=64)
    description: str = Field(default="", max_length=2000)
    @field_validator("slug")
    @classmethod
    def valid_slug(cls, value: str) -> str:
        value = value.strip().lower()
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Use letters, numbers, underscores, or hyphens")
        return value

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    slug: Optional[str] = Field(default=None, max_length=128)
    description: str = Field(default="", max_length=10000)
    category: str = Field(default="general", max_length=64)
    tags: list[str] = Field(default_factory=list, max_length=30)
    visibility: str = "private"
    license: str = Field(default="All rights reserved", max_length=64)
    org_id: Optional[str] = None
    manifest: dict = Field(default_factory=dict)
    @field_validator("visibility")
    @classmethod
    def valid_visibility(cls, value: str) -> str:
        if value not in {"public", "private"}:
            raise ValueError("Visibility must be public or private")
        return value

class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=256)
    description: Optional[str] = Field(default=None, max_length=10000)
    category: Optional[str] = Field(default=None, max_length=64)
    tags: Optional[list[str]] = Field(default=None, max_length=30)
    visibility: Optional[str] = None
    license: Optional[str] = Field(default=None, max_length=64)
    archived: Optional[bool] = None
    manifest: Optional[dict] = None
    @field_validator("visibility")
    @classmethod
    def valid_visibility(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in {"public", "private"}:
            raise ValueError("Visibility must be public or private")
        return value

class RevisionCreate(BaseModel):
    message: str = Field(default="", max_length=2000)

class ProposalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    description: str = Field(default="", max_length=10000)

class ProposalUpdate(BaseModel):
    status: str
    @field_validator("status")
    @classmethod
    def valid_status(cls, value: str) -> str:
        if value not in {"open", "approved", "rejected", "merged"}:
            raise ValueError("Invalid proposal status")
        return value

class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    file_id: Optional[str] = None

class CollaboratorCreate(BaseModel):
    username: str
    role: str = "viewer"
    @field_validator("role")
    @classmethod
    def valid_role(cls, value: str) -> str:
        if value not in {"editor", "viewer"}:
            raise ValueError("Collaborator role must be editor or viewer")
        return value

class VariationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    description: str = Field(default="", max_length=5000)
    revision_id: Optional[str] = None

class ReportCreate(BaseModel):
    project_id: Optional[str] = None
    reason: str = Field(min_length=1, max_length=5000)
