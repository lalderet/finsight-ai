import { Card, CardTitle } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { DocumentRecord } from "@/lib/types";

const STATUS_TONE: Record<string, "Low" | "Medium" | "High" | "default"> = {
  processed: "Low",
  processing: "Medium",
  pending: "default",
  failed: "High",
};

export function DocumentList({ documents }: { documents: DocumentRecord[] }) {
  return (
    <Card>
      <CardTitle>Documents ({documents.length})</CardTitle>
      {documents.length === 0 ? (
        <p className="text-sm text-muted">No documents uploaded yet.</p>
      ) : (
        <ul className="space-y-2">
          {documents.map((doc) => (
            <li
              key={doc.id}
              className="flex items-center justify-between rounded-md border border-border px-3 py-2"
            >
              <div>
                <div className="text-sm font-medium">{doc.title}</div>
                <div className="text-xs text-muted">{doc.document_type}</div>
              </div>
              <Badge tone={STATUS_TONE[doc.status] ?? "default"}>{doc.status}</Badge>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
