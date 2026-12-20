from pathlib import Path
from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.document import KnowledgeDocumentResponse
from app.services.document_processing.upload_service import save_uploaded_file
from app.services.document_service import (
    create_document_record,
    process_document_in_background,
)
from app.services.workspace_access import get_workspace_access


router = APIRouter(prefix="/workspaces", tags=["Knowledge Base"])


@router.post(
    "/{workspace_id}/documents",
    response_model=KnowledgeDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    background_tasks: BackgroundTasks,
    workspace_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_workspace_access(db, workspace_id, current_user)

    file_data = await save_uploaded_file(file, workspace_id)

    try:
        document = create_document_record(
            db=db,
            workspace_id=workspace_id,
            uploaded_by_id=current_user.id,
            file_data=file_data,
        )
    except Exception:
        Path(file_data["storage_path"]).unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to save document metadata.",
        )

    background_tasks.add_task(
        process_document_in_background,
        document.id,
    )

    return document