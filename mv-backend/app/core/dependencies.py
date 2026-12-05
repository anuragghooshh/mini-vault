from functools import lru_cache

from app.services.storage import LocalStorage
from app.services.metadata import MetadataService

@lru_cache
def get_storage():
    return LocalStorage()

@lru_cache
def get_metadata():
    return MetadataService()