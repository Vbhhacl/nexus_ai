
import hashlib
import re
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings


CHUNK_SIZE = 1024 * 1024  # 1 MB


async def save_uploaded_file(
    upload_file: UploadFile,
    workspace_id: UUID,
) -> dict:
    """Validate and securely save an uploaded document."""

    original_filename = Path(
        upload_file.filename or ""
    ).name

    if not original_filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    extension = Path(original_filename).suffix.lower()

    if extension not in settings.ALLOWED_DOCUMENT_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported document format.",
        )

    safe_filename = re.sub(
        r"[^a-zA-Z0-9._-]",
        "_",
        original_filename,
    )[:255]

    storage_dir = (
        Path(settings.DOCUMENT_STORAGE_DIR)
        / str(workspace_id)
    )

    storage_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}{extension}"
    destination = storage_dir / stored_filename

    max_size = settings.MAX_DOCUMENT_SIZE_MB * 1024 * 1024
    file_size = 0
    checksum = hashlib.sha256()

    try:
        with destination.open("xb") as file:
            while True:
                chunk = await upload_file.read(CHUNK_SIZE)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > max_size:
                    raise HTTPException(
                        status_code =status.HTTP_413_CONTENT_TOO_LARGE,
                        detail="Document exceeds the maximum allowed size.",
                    )

                checksum.update(chunk)
                file.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded document is empty.",
            )

        return {
            "original_filename": safe_filename,
            "storage_path": destination.as_posix(),
            "content_type": (
                upload_file.content_type
                or "application/octet-stream"
            ),
            "file_size_bytes": file_size,
            "checksum_sha256": checksum.hexdigest(),
        }

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    finally:
        await upload_file.close()
