from typing import Annotated
import uuid

from fastapi import APIRouter, UploadFile,File, HTTPException, status, Depends
from fastapi.responses import FileResponse
from pathlib import PurePath

from app.services.storage import LocalStorage
from app.services.metadata import MetadataService
from app.schemas.file import (
    FileMetadata,
    FileUploadResponse,
    FileListResponse
)
from app.core.config import settings
from app.core.dependencies import get_metadata,get_storage

router = APIRouter(prefix="/api/files", tags=["Files"])

StorageDep =Annotated[
    LocalStorage,
    Depends(get_storage)
]

MetadataDep = Annotated[
    MetadataService,
    Depends(get_metadata)
]

@router.post(
    "/upload",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_file(file:UploadFile=File(...),
    storage: StorageDep = None,
    metadata: MetadataDep= None,
):
    file_id = str(uuid.uuid4())

    file_name = PurePath((file.filename or "unnamed").replace("\\", "/")).name
    content_type = file.content_type or "application/octet-stream"

    try:
        if not file_name:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )
            
        result = await storage.save(
            file_id=file_id,
            file=file.file,
            file_name=file_name,
        )

        metadata.create(
            file_id=file_id,
            file_name=file_name,
            content_type=content_type,
            size=result["size"],
        )

        file_metadata = metadata.get(file_id)

        return {
            "message": "File uploaded successfully",
            "file" : file_metadata,
        }
    except ValueError as exc:
        await storage.delete(file_id)
        raise HTTPException(
            status_code=413,
            detail=str(exc),
        )
    except Exception:
        await storage.delete(file_id)
        raise HTTPException(
            status_code=500,
            detail="Failed to upload file",
        )
    finally:
        await file.close()

@router.get("", response_model=FileListResponse)
async def list_files(storage: StorageDep = None,
    metadata: MetadataDep= None,):
    files = metadata.list_all()

    return {
        "files": files,
        "total": len(files),
    }

@router.get("/{file_id}", response_model=FileMetadata)
async def get_file(file_id:uuid.UUID,storage: StorageDep = None,
    metadata: MetadataDep= None,):
    file = metadata.get(str(file_id))

    if not file:
        raise HTTPException(
            status_code=404,
            detail="File not found",
        )

    return file

@router.get("/{file_id}/download")
async def download_file(file_id:uuid.UUID,storage: StorageDep = None,
    metadata: MetadataDep= None,):
    file_id = str(file_id)
    file = metadata.get(file_id)

    if not file:
        raise HTTPException(
            status_code=404,
            detail="File not found",
        )

    try:
        file_path = await storage.get(file_id)

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="File not found",
        )

    return FileResponse(
        path=file_path,
        filename=file["file_name"],
        media_type=file["content_type"],
    )

@router.delete("/{file_id}")
async def delete_file(file_id: uuid.UUID,storage: StorageDep = None,
    metadata: MetadataDep= None,):
    file_id = str(file_id)
    file = metadata.get(file_id)

    if not file:
        raise HTTPException(
            status_code=404,
            detail="File not found",
        )

    deleted = await storage.delete(file_id)
    if not deleted:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete file",
        )

    metadata.delete(file_id)

    return {
        "message": "File deleted successfully",
        "file_id": file_id,
    }