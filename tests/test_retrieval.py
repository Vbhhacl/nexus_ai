from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.models.workspace import Workspace
from app.services.retrieval_service import search_similar_chunks


def main():
    db: Session = SessionLocal()

    try:
        workspace = db.query(Workspace).filter(
            Workspace.slug == "nexus-research-lab"
        ).first()

        if workspace is None:
            raise RuntimeError("NEXUS Research Lab workspace not found.")

        queries = [
            "How does the platform process uploaded files?",
            "Which technology stores vector representations?",
            "What security permissions do workspace users have?",
        ]

        for query in queries:
            print("\n" + "=" * 70)
            print("QUERY:", query)
            print("=" * 70)

            results = search_similar_chunks(
                db=db,
                workspace_id=workspace.id,
                query=query,
                top_k=3,
            )

            if not results:
                print("No matching chunks found.")
                continue

            for result in results:
                print("\nFilename:", result["filename"])
                print("Chunk:", result["chunk_index"])
                print("Similarity:", result["similarity_score"])
                print("Content:", result["content"])

    finally:
        db.close()


if __name__ == "__main__":
    main()