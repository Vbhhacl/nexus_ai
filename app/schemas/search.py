from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    min_similarity: float = Field(default=0.15, ge=-1.0, le=1.0)


class SearchResult(BaseModel):
    document_id: str
    filename: str
    chunk_index: int
    content: str
    similarity_score: float


class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[SearchResult]