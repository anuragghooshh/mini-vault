from datetime import datetime
from pydantic import BaseModel

class FileMetadata(BaseModel):
    file_id:str
    file_name: str
    content_type: str
    size: int
    created_at: datetime

class FileUploadResponse(BaseModel):
    message: str
    file: FileMetadata

class FileListResponse(BaseModel):
    files: list[FileMetadata]
    total: int
