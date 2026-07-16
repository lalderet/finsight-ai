"use client";

import { useState } from "react";
import { Card, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { api, ApiError } from "@/lib/api";

const DOCUMENT_TYPES = [
  "10-K",
  "10-Q",
  "earnings_transcript",
  "investor_presentation",
  "pdf",
  "txt",
  "md",
  "other",
];

export function DocumentUpload({
  ticker,
  onUploaded,
}: {
  ticker: string;
  onUploaded: () => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [documentType, setDocumentType] = useState("10-K");
  const [status, setStatus] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function handleUpload() {
    if (!file) {
      setStatus("Select a file first.");
      return;
    }
    setBusy(true);
    setStatus("Uploading...");
    try {
      const uploadRes = await api.uploadDocument(
        ticker,
        file,
        title || file.name,
        documentType
      );
      setStatus("Processing (extracting, chunking, embedding)...");
      const processRes = await api.processDocument(uploadRes.document.id);
      setStatus(
        `Done: ${processRes.status} — ${processRes.chunk_count} chunks created.`
      );
      setFile(null);
      setTitle("");
      onUploaded();
    } catch (err) {
      setStatus(err instanceof ApiError ? `Error: ${err.message}` : "Upload failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <CardTitle>Upload Document</CardTitle>
      <div className="space-y-3">
        <input
          type="file"
          accept=".pdf,.txt,.md,.markdown"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-muted file:mr-3 file:rounded-md file:border-0 file:bg-primary file:px-3 file:py-2 file:text-sm file:text-white"
        />
        <Input
          placeholder="Document title (optional)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <select
          value={documentType}
          onChange={(e) => setDocumentType(e.target.value)}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-white"
        >
          {DOCUMENT_TYPES.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>
        <Button onClick={handleUpload} disabled={busy} className="w-full">
          {busy ? "Working..." : "Upload & Process"}
        </Button>
        {status && <p className="text-xs text-muted">{status}</p>}
      </div>
    </Card>
  );
}
