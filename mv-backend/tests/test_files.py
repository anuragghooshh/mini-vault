import io

def test_upload_file(client):

    response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "hello.txt",
                io.BytesIO(b"Hello CloudDrop!"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "File uploaded successfully"
    assert data["file"]["file_name"] == "hello.txt"
    assert data["file"]["size"] == 16

    assert "file_id" in data["file"]


def test_list_files(client):

    client.post(
        "/api/files/upload",
        files={
            "file": (
                "hello.txt",
                io.BytesIO(b"Hello CloudDrop!"),
                "text/plain"
            )
        }
    )

    response = client.get("/api/files")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["files"]) == 1


def test_get_file_metadata(client):

    upload_response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "hello.txt",
                io.BytesIO(b"Hello CloudDrop!"),
                "text/plain"
            )
        }
    )

    file_id = upload_response.json()["file"]["file_id"]

    response = client.get(f"/api/files/{file_id}")

    assert response.status_code == 200
    assert response.json()["file_name"] == "hello.txt"


def test_download_file(client):

    upload_response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "hello.txt",
                io.BytesIO(b"Hello CloudDrop!"),
                "text/plain"
            )
        }
    )

    file_id = upload_response.json()["file"]["file_id"]

    response = client.get(
        f"/api/files/{file_id}/download"
    )

    assert response.status_code == 200
    assert response.content == b"Hello CloudDrop!"


def test_delete_file(client):

    upload_response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "hello.txt",
                io.BytesIO(b"Hello CloudDrop!"),
                "text/plain"
            )
        }
    )

    file_id = upload_response.json()["file"]["file_id"]

    response = client.delete(f"/api/files/{file_id}")

    assert response.status_code == 200

    metadata_response = client.get(
        f"/api/files/{file_id}"
    )

    assert metadata_response.status_code == 404


def test_upload_file_too_large(client):

    large_content = b"A" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "large.txt",
                io.BytesIO(large_content),
                "text/plain"
            )
        }
    )

    assert response.status_code == 413


def test_get_nonexistent_file(client):
    response = client.get(
        "/api/files/00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404


def test_download_nonexistent_file(client):
    response = client.get(
        "/api/files/00000000-0000-0000-0000-000000000001/download"
    )

    assert response.status_code == 404


def test_delete_nonexistent_file(client):
    response = client.delete(
        "/api/files/00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404


def test_invalid_file_id(client):
    response = client.get("/api/files/not-a-uuid")

    assert response.status_code == 422


def test_empty_file_upload(client):

    response = client.post(
        "/api/files/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 413