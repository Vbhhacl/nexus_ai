from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.search import (
    SearchRequest,
    SearchResponse,
    SearchResult,
)
from app.services.retrieval_service import search_similar_chunks
from app.services.workspace_access import get_workspace_access


router = APIRouter(
    prefix="/workspaces",
    tags=["Semantic Search"],
)


@router.post(
    "/{workspace_id}/search",
    response_model=SearchResponse,
)
def semantic_search(
    workspace_id: UUID,
    request: SearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_workspace_access(db, workspace_id, current_user)

    results = search_similar_chunks(
        db=db,
        workspace_id=workspace_id,
        query=request.query,
        top_k=request.top_k,
        min_similarity=request.min_similarity,
    )

    return SearchResponse(
        query=request.query,
        total_results=len(results),
        results=[
            SearchResult(**result)
            for result in results
        ],
    )