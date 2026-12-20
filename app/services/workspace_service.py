
import re
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.db.models.workspace_member import WorkspaceMember
from app.db.models.workspace import Workspace
from app.db.models.user import User
from fastapi import HTTPException, status
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceMemberCreate,
    WorkspaceMemberRoleUpdate
)

def generate_unique_slug(db: Session, name: str) -> str:
    base_slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

    if not base_slug:
        base_slug = "workspace"

    slug = base_slug
    counter = 1

    while db.scalar(
        select(Workspace.id).where(Workspace.slug == slug)
    ) is not None:
        counter += 1
        slug = f"{base_slug}-{counter}"

    return slug


def create_workspace(
    db: Session,
    workspace_data: WorkspaceCreate,
    owner: User
) -> Workspace:

    workspace = Workspace(
        name=workspace_data.name,
        slug=generate_unique_slug(db, workspace_data.name),
        description=workspace_data.description,
        owner_id=owner.id
    )

    db.add(workspace)
    db.commit()
    db.refresh(workspace)

    return workspace

def get_user_workspaces(
    db: Session,
    user: User
) -> list[Workspace]:

    statement = (
        select(Workspace)
        .where(
            or_(
                Workspace.owner_id == user.id,
                Workspace.id.in_(
                    select(WorkspaceMember.workspace_id).where(
                        WorkspaceMember.user_id == user.id
                    )
                )
            )
        )
        .order_by(Workspace.created_at.desc())
    )

    return list(db.scalars(statement).all())

def add_workspace_member(
    db: Session,
    workspace_id,
    member_data: WorkspaceMemberCreate,
    current_user: User
) -> WorkspaceMember:

    # 1. Find workspace
    workspace = db.scalar(
        select(Workspace).where(Workspace.id == workspace_id)
    )

    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # 2. Check owner/admin permission
    is_owner = workspace.owner_id == current_user.id

    is_admin = db.scalar(
        select(WorkspaceMember.id).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == current_user.id,
            WorkspaceMember.role == "admin"
        )
    ) is not None

    if not is_owner and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace owners and admins can add members"
        )

    # 3. Find invited user
    invited_user = db.scalar(
        select(User).where(User.email == member_data.email)
    )

    if invited_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # 4. Prevent adding workspace owner as a member
    if invited_user.id == workspace.owner_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Workspace owner already has full access"
        )

    # 5. Prevent duplicate membership
    existing_member = db.scalar(
        select(WorkspaceMember.id).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == invited_user.id
        )
    )

    if existing_member is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a workspace member"
        )

    # 6. Create membership
    membership = WorkspaceMember(
        workspace_id=workspace_id,
        user_id=invited_user.id,
        role=member_data.role
    )

    db.add(membership)
    db.commit()
    db.refresh(membership)

    return membership

def get_workspace_members(
    db: Session,
    workspace_id,
    current_user: User
) -> list[WorkspaceMember]:

    # 1. Find workspace
    workspace = db.scalar(
        select(Workspace).where(Workspace.id == workspace_id)
    )

    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # 2. Check workspace access
    is_owner = workspace.owner_id == current_user.id

    is_member = db.scalar(
        select(WorkspaceMember.id).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == current_user.id
        )
    ) is not None

    if not is_owner and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this workspace"
        )

    # 3. Fetch workspace members
    statement = (
        select(WorkspaceMember)
        .where(WorkspaceMember.workspace_id == workspace_id)
        .order_by(WorkspaceMember.created_at.asc())
    )

    return list(db.scalars(statement).all())

def update_workspace_member_role(
    db: Session,
    workspace_id,
    user_id,
    role_data: WorkspaceMemberRoleUpdate,
    current_user: User
) -> WorkspaceMember:

    # 1. Find workspace
    workspace = db.scalar(
        select(Workspace).where(Workspace.id == workspace_id)
    )

    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # 2. Only workspace owner can change roles
    if workspace.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the workspace owner can change member roles"
        )

    # 3. Find target membership
    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id
        )
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member not found"
        )

    # 4. Update role
    membership.role = role_data.role

    db.commit()
    db.refresh(membership)

    return membership


def remove_workspace_member(
    db: Session,
    workspace_id,
    user_id,
    current_user: User
) -> None:

    # 1. Find workspace
    workspace = db.scalar(
        select(Workspace).where(Workspace.id == workspace_id)
    )

    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # 2. Find target membership
    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id
        )
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member not found"
        )

    # 3. Check permissions
    is_owner = workspace.owner_id == current_user.id

    if not is_owner:
        # Only workspace admins can remove ordinary members
        current_membership = db.scalar(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == current_user.id
            )
        )

        if (
            current_membership is None
            or current_membership.role != "admin"
            or membership.role != "member"
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to remove this member"
            )

    # 4. Remove membership
    db.delete(membership)
    db.commit()
