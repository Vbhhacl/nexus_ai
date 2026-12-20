
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.document_chunk import DocumentChunk
from app.db.models.knowledge_document import KnowledgeDocument
from app.services.document_processing.chunker import TextChunk


def store_document_chunks(
    db: Session,
    document: KnowledgeDocument,
    workspace_id: UUID,
    chunks: list[TextChunk],
    embeddings: list[list[float]],
) -> int:
    """
    Store document chunks and their embeddings.

    The document and workspace IDs are supplied by the
    authenticated application workflow, not the uploaded file.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if document.workspace_id != workspace_id:
        raise ValueError(
            "Document does not belong to the specified workspace."
        )

    if document.status not in {"pending", "processing"}:
        raise ValueError(
            "Document is not in a state that allows chunk storage."
        )

    if not chunks:
        raise ValueError("At least one chunk is required.")

    for embedding in embeddings:
        if len(embedding) != 384:
            raise ValueError(
                "Each embedding must contain exactly 384 values."
            )

    try:
        records = [
            DocumentChunk(
                document_id=document.id,
                workspace_id=workspace_id,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                embedding=embedding,
                token_count=chunk.word_count,
                metadata_json={
                    "source_filename": document.original_filename,
                },
            )
            for chunk, embedding in zip(
                chunks,
                embeddings,
                strict=True,
            )
        ]

        db.add_all(records)

        document.chunk_count = len(records)
        document.status = "completed"
        document.error_message = None

        db.commit()

        return len(records)

    except Exception:
        db.rollback()
        raise
