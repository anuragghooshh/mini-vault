from app.services.metadata import MetadataService

metadata = MetadataService()

metadata.create(
    file_id="test-123",
    file_name="hello.txt",
    content_type="text/plain",
    size=16
)

print("GET:", metadata.get("test-123"))

print("LIST:", metadata.list_all())

print("DELETE:", metadata.delete("test-123"))
