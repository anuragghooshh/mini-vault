
"use client";

import { useEffect, useState } from "react";

const API_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
).replace(/\/$/, "");

type FileMetadata = {
  file_id: string;
  file_name: string;
  content_type: string;
  size: number;
  created_at: string;
};

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function Home() {
  const [files, setFiles] = useState<FileMetadata[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadFiles() {
    try {
      const response = await fetch(`${API_URL}/api/files`);
      if (!response.ok) throw new Error("Could not load files");

      const data = await response.json();
      setFiles(data.files);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    }
  }

  useEffect(() => {
    loadFiles();
  }, []);

  async function uploadFile(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;

    if (!selectedFile) {
      setError("Please select a file first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_URL}/api/files/upload`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Upload failed");
      }

      setSelectedFile(null);
      form.reset();
      await loadFiles();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  async function deleteFile(fileId: string) {
    setError("");

    try {
      const response = await fetch(`${API_URL}/api/files/${fileId}`, {
        method: "DELETE",
      });

      if (!response.ok) throw new Error("Delete failed");

      await loadFiles();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 px-6 py-16 text-white">
      <div className="mx-auto max-w-3xl">
        <header className="mb-10">
          <h1 className="text-4xl font-bold tracking-tight">MiniVault</h1>
          <p className="mt-2 text-slate-400">
            A simple place to store and manage your files.
          </p>
        </header>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="mb-4 text-xl font-semibold">Upload a file</h2>

          <form onSubmit={uploadFile} className="space-y-4">
            <input
              type="file"
              onChange={(event) =>
                setSelectedFile(event.target.files?.[0] || null)
              }
              className="block w-full text-sm text-slate-300 file:mr-4 file:rounded-lg file:border-0 file:bg-blue-600 file:px-4 file:py-2 file:text-white hover:file:bg-blue-500"
            />

            <button
              type="submit"
              disabled={loading || !selectedFile}
              className="rounded-lg bg-blue-600 px-5 py-2 font-medium hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Uploading..." : "Upload"}
            </button>
          </form>
        </section>

        {error && (
          <p className="mt-5 rounded-lg bg-red-950 p-3 text-red-300">
            {error}
          </p>
        )}

        <section className="mt-10">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-xl font-semibold">Your files</h2>
            <button
              onClick={loadFiles}
              className="text-sm text-blue-400 hover:text-blue-300"
            >
              Refresh
            </button>
          </div>

          {files.length === 0 ? (
            <p className="rounded-xl border border-slate-800 p-6 text-slate-400">
              No files uploaded yet.
            </p>
          ) : (
            <div className="space-y-3">
              {files.map((file) => (
                <div
                  key={file.file_id}
                  className="flex items-center justify-between gap-4 rounded-xl border border-slate-800 bg-slate-900 p-4"
                >
                  <div className="min-w-0">
                    <p className="truncate font-medium">{file.file_name}</p>
                    <p className="mt-1 text-sm text-slate-400">
                      {formatSize(file.size)}
                    </p>
                  </div>

                  <div className="flex shrink-0 gap-3">
                    <a
                      href={`${API_URL}/api/files/${file.file_id}/download`}
                      className="text-sm text-blue-400 hover:text-blue-300"
                    >
                      Download
                    </a>

                    <button
                      onClick={() => deleteFile(file.file_id)}
                      className="text-sm text-red-400 hover:text-red-300"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
