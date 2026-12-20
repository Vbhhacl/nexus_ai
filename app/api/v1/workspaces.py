from fastapi import APIRouter, Depends, status, Response
from sqlalchemy.orm import Session
from uuid import UUID
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.db.models.user import User
from app.services.workspace_service import (
    create_workspace,
    get_user_workspaces,
    add_workspace_member,
    get_workspace_members,
    update_workspace_member_role,
    remove_workspace_member
)

from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceResponse,
    WorkspaceMemberCreate,
    WorkspaceMemberResponse,
    WorkspaceMemberRoleUpdate
)
router = APIRouter()


@router.post(
    "/",
    response_model=WorkspaceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_workspace(
    workspace_data: WorkspaceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_workspace(
        db=db,
        workspace_data=workspace_data,
        owner=current_user
    )


@router.get(
    "/",
    response_model=list[WorkspaceResponse],
    status_code=status.HTTP_200_OK
)
def list_workspaces(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_workspaces(
        db=db,
        user=current_user
    )

@router.post(
    "/{workspace_id}/members",
    response_model=WorkspaceMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_member_to_workspace(
    workspace_id: UUID,
    member_data: WorkspaceMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return add_workspace_member(
        db=db,
        workspace_id=workspace_id,
        member_data=member_data,
        current_user=current_user
    )
@router.get(
    "/{workspace_id}/members",
    response_model=list[WorkspaceMemberResponse],
    status_code=status.HTTP_200_OK
)
def list_workspace_members(
    workspace_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_workspace_members(
        db=db,
        workspace_id=workspace_id,
        current_user=current_user
    )

from app.services.workspace_service import (
    create_workspace,
    get_user_workspaces,
    add_workspace_member,
    get_workspace_members,
    update_workspace_member_role
)

@router.patch(
    "/{workspace_id}/members/{user_id}",
    response_model=WorkspaceMemberResponse,
    status_code=status.HTTP_200_OK
)
def update_member_role(
    workspace_id: UUID,
    user_id: UUID,
    role_data: WorkspaceMemberRoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_workspace_member_role(
        db=db,
        workspace_id=workspace_id,
        user_id=user_id,
        role_data=role_data,
        current_user=current_user
    )

@router.delete(
    "/{workspace_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_member_from_workspace(
    workspace_id: UUID,
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    remove_workspace_member(
        db=db,
        workspace_id=workspace_id,
        user_id=user_id,
        current_user=current_user
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
