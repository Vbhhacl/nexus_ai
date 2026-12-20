from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.knowledge_document import KnowledgeDocument
from pathlib import Path

from app.db.session import SessionLocal
from app.services.document_processing.processor import process_document

def create_document_record(
    db: Session,
    workspace_id: UUID,
    uploaded_by_id: UUID,
    file_data: dict,
) -> KnowledgeDocument:
    """Create and persist a knowledge document record."""

    document = KnowledgeDocument(
        workspace_id=workspace_id,
        uploaded_by_id=uploaded_by_id,
        original_filename=file_data["original_filename"],
        storage_path=file_data["storage_path"],
        content_type=file_data["content_type"],
        file_size_bytes=file_data["file_size_bytes"],
        checksum_sha256=file_data["checksum_sha256"],
        status="pending",
        chunk_count=0,
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)
        return document
    except Exception:
        db.rollback()
        raise

def process_document_in_background(document_id: UUID) -> None:
    """Process an uploaded document using an independent database session."""

    db = SessionLocal()

    try:
        document = db.get(KnowledgeDocument, document_id)

        if document is None:
            return

        process_document(
            db=db,
            document=document,
            workspace_id=document.workspace_id,
            file_path=Path(document.storage_path),
        )

    except Exception as exc:
        print(f"Background document processing failed: {exc}")

    finally:
        db.close()