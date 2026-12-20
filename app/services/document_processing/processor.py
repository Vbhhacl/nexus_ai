
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.knowledge_document import KnowledgeDocument
from app.services.document_processing.extractor import extract_text
from app.services.document_processing.chunker import split_text
from app.services.document_processing.embedder import generate_embeddings
from app.services.document_processing.storage import store_document_chunks


def process_document(
    db: Session,
    document: KnowledgeDocument,
    workspace_id: UUID,
    file_path: str | Path,
) -> int:
    """
    Run the complete document-processing pipeline.
    """

    if document.workspace_id != workspace_id:
        raise ValueError(
            "Document does not belong to this workspace."
        )

    if document.status not in {"pending", "failed"}:
        raise ValueError(
            "Document cannot be processed in its current state."
        )

    try:
        document.status = "processing"
        document.error_message = None
        db.commit()

        text = extract_text(file_path)

        chunks = split_text(text)

        embeddings = generate_embeddings(
            [chunk.content for chunk in chunks]
        )

        return store_document_chunks(
            db=db,
            document=document,
            workspace_id=workspace_id,
            chunks=chunks,
            embeddings=embeddings,
        )

    except Exception as exc:
        db.rollback()

        document.status = "failed"
        document.error_message = str(exc)[:2000]

        db.commit()
        raise
