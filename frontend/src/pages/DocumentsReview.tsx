import { useState } from "react";
import { ApiError, api } from "../lib/api";
import { useLiveData } from "../lib/hooks";
import { Empty, ErrorBox, Loading, Panel, StatusBadge } from "../components/ui";

interface DocumentRow {
  id: number;
  application_code: string;
  applicant_name: string;
  doc_type: string;
  original_filename: string;
  status: string;
  sha256: string;
  review_notes: string | null;
}

export default function DocumentsReview() {
  const pending = useLiveData<DocumentRow[]>("/admin/documents?status=Pending");
  const all = useLiveData<DocumentRow[]>("/admin/documents?status=");
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<number | null>(null);

  const decide = async (id: number, decision: "Verified" | "Rejected") => {
    setBusy(id);
    setError(null);
    try {
      const body = new FormData();
      body.append("decision", decision);
      if (notes[id]) body.append("notes", notes[id]);
      await api(`/applications/documents/${id}/verify`, { method: "PUT", body });
      pending.refresh();
      all.refresh();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Review failed");
    } finally {
      setBusy(null);
    }
  };

  return (
    <div>
      <h1 className="page-title">Document review</h1>
      <p className="text-sm text-gray-500 mb-4">
        Human verification workflow. Automatic checks cover type, size and duplicates only — not authenticity.
      </p>
      {error && <div className="mb-4"><ErrorBox message={error} /></div>}

      <Panel title="Awaiting review">
        {pending.loading && <Loading />}
        {pending.error && <ErrorBox message={pending.error} />}
        {pending.data?.length === 0 && <Empty message="No documents are awaiting review." />}
        {pending.data?.map((document) => (
          <div key={document.id} className="border rounded p-3 mb-3">
            <div className="flex flex-wrap justify-between gap-2 mb-1">
              <span className="font-medium text-sm">{document.doc_type} — {document.original_filename}</span>
              <StatusBadge status={document.status} />
            </div>
            <p className="text-xs text-gray-500">{document.applicant_name} · {document.application_code}</p>
            <p className="text-xs font-mono text-gray-400">SHA-256 {document.sha256.slice(0, 16)}…</p>
            <div className="flex flex-wrap gap-2 mt-3">
              <input
                className="border rounded p-2 text-sm flex-1 min-w-40"
                placeholder="Review notes"
                value={notes[document.id] ?? ""}
                onChange={(e) => setNotes({ ...notes, [document.id]: e.target.value })}
              />
              <button disabled={busy === document.id} onClick={() => decide(document.id, "Verified")} className="btn btn-primary">Verify</button>
              <button disabled={busy === document.id} onClick={() => decide(document.id, "Rejected")} className="btn btn-danger">Reject</button>
            </div>
          </div>
        ))}
      </Panel>

      <Panel title="Recently reviewed">
        {all.loading && <Loading />}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="bg-gray-100 text-left">
              <th className="p-2">Applicant</th><th className="p-2">Document</th><th className="p-2">Status</th><th className="p-2">Notes</th>
            </tr></thead>
            <tbody>
              {all.data?.filter((item) => item.status !== "Pending").map((item) => (
                <tr key={item.id} className="border-t">
                  <td className="p-2">{item.applicant_name}</td>
                  <td className="p-2">{item.doc_type}</td>
                  <td className="p-2"><StatusBadge status={item.status} /></td>
                  <td className="p-2 text-xs text-gray-500">{item.review_notes ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
