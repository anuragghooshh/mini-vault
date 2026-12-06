from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

class StorageService(ABC):
    @abstractmethod
    async def save(
        self,
        file_id:str,
        file:BinaryIO,
        file_name:str,
    ) -> dict:
        pass

    @abstractmethod
    async def get(
        self,
        file_id:str,
    ) -> BinaryIO:
        pass

    @abstractmethod
    async def delete(
        self,
        file_id:str,
    ) -> bool:
        pass

    @abstractmethod
    async def list_files(
        self,
        file_id:str,
    ) -> list[dict]:
        pass


import aiofiles
from pathlib import Path

from app.core.config import settings


class LocalStorage(StorageService):

    def __init__(self, storage_dir: Path = None):
        self.storage_dir = storage_dir or settings.STORAGE_DIR

        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def _get_path(self, file_id: str) -> Path:
        return self.storage_dir / file_id

    async def save(
        self,
        file_id: str,
        file: BinaryIO,
        file_name: str
    ) -> dict:

        file_path = self._get_path(file_id)

        file_size = 0

        try:
            async with aiofiles.open(file_path, "wb") as out_file:

                while chunk := file.read(1024 * 1024):

                    await out_file.write(chunk)

                    file_size += len(chunk)

                    if file_size > settings.MAX_FILE_SIZE:
                        raise ValueError("File size exceeds the maximum allowed size")

            if file_size == 0:
                raise ValueError("Empty files are not allowed")

            return {
                "file_id": file_id,
                "file_name": file_name,
                "size": file_size
            }
        except Exception:
            file_path.unlink(missing_ok=True)
            raise

    async def get(self, file_id: str) -> Path:

        file_path = self._get_path(file_id)

        if not file_path.exists():
            raise FileNotFoundError("File not found")

        return file_path

    async def delete(self, file_id: str) -> bool:

        file_path = self._get_path(file_id)

        if not file_path.exists():
            return False

        file_path.unlink()

        return True

    async def list_files(self) -> list[dict]:

        files = []

        for file_path in self.storage_dir.iterdir():

            if file_path.is_file():

                files.append({
                    "file_id": file_path.name,
                    "size": file_path.stat().st_size
                })

        return files