
import asyncio
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.services.document_processing.upload_service import (
    save_uploaded_file,
)


async def test_valid_upload():
    upload = UploadFile(
        filename="sample.txt",
        file=BytesIO(b"NEXUS AI secure upload test"),
    )

    result = await save_uploaded_file(upload, uuid4())

    assert result["original_filename"] == "sample.txt"
    assert result["file_size_bytes"] == 27
    assert len(result["checksum_sha256"]) == 64
    assert Path(result["storage_path"]).exists()

    Path(result["storage_path"]).unlink(missing_ok=True)
    Path(result["storage_path"]).parent.rmdir()

    print("PASS: Valid upload")


async def test_unsupported_extension():
    upload = UploadFile(
        filename="malware.exe",
        file=BytesIO(b"invalid file"),
    )

    try:
        await save_uploaded_file(upload, uuid4())
    except HTTPException as exc:
        assert exc.status_code == 400
        print("PASS: Unsupported extension rejected")
    else:
        raise AssertionError("Unsupported file was accepted")


async def test_oversized_upload():
    upload = UploadFile(
        filename="large.txt",
        file=BytesIO(b"A" * (11 * 1024 * 1024)),
    )

    try:
        await save_uploaded_file(upload, uuid4())
    except HTTPException as exc:
        assert exc.status_code == 413
        print("PASS: Oversized upload rejected")
    else:
        raise AssertionError("Oversized file was accepted")


async def main():
    await test_valid_upload()
    await test_unsupported_extension()
    await test_oversized_upload()


if __name__ == "__main__":
    asyncio.run(main())
