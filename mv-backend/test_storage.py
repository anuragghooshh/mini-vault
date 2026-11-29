import asyncio
import io
import uuid

from app.services.storage import LocalStorage


async def main():

    storage = LocalStorage()

    file_id = str(uuid.uuid4())

    # 1. Save
    fake_file = io.BytesIO(b"Hello CloudDrop!")

    result = await storage.save(
        file_id,
        fake_file,
        "hello.txt"
    )

    print("SAVE:", result)

    # 2. Get
    path = await storage.get(file_id)

    print("GET:", path)

    # 3. List
    files = await storage.list_files()

    print("LIST:", files)

    # 4. Delete
    deleted = await storage.delete(file_id)

    print("DELETE:", deleted)


asyncio.run(main())
