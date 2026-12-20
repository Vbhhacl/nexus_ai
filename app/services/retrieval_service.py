
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.document_chunk import DocumentChunk
from app.db.models.knowledge_document import KnowledgeDocument
from app.services.document_processing.embedder import generate_embeddings


def search_similar_chunks(
    db: Session,
    workspace_id: UUID,
    query: str,
    top_k: int = 5,
    min_similarity: float = 0.15,
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    query_embedding = generate_embeddings([query.strip()])[0]

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    ).label("distance")

    statement = (
        select(
            DocumentChunk,
            KnowledgeDocument.original_filename,
            distance,
        )
        .join(
            KnowledgeDocument,
            DocumentChunk.document_id == KnowledgeDocument.id,
        )
        .where(
            DocumentChunk.workspace_id == workspace_id,
            DocumentChunk.embedding.is_not(None),
            KnowledgeDocument.status == "completed",
            (1 - distance) >= min_similarity,
        )
        .order_by(distance)
        .limit(top_k)
    )

    results = db.execute(statement).all()

    return [
        {
            "document_id": str(chunk.document_id),
            "filename": filename,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "similarity_score": round(1 - float(distance_value), 4),
        }
        for chunk, filename, distance_value in results
    ]
