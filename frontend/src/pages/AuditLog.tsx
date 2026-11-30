import { useLiveData } from "../lib/hooks";
import { Empty, ErrorBox, Loading, Panel } from "../components/ui";

interface AuditEntry {
  id: number;
  actor_username: string;
  actor_role: string;
  action: string;
  entity_type: string;
  entity_id: string | null;
  details: unknown;
  created_at: string;
}

export default function AuditLog() {
  const logs = useLiveData<AuditEntry[]>("/admin/audit");
  return (
    <div>
      <h1 className="page-title">Audit log</h1>
      <p className="text-sm text-gray-500 mb-4">Consequential actions recorded from actual database events.</p>
      <Panel title="Recent events">
        {logs.loading && <Loading />}
        {logs.error && <ErrorBox message={logs.error} />}
        {logs.data?.length === 0 && <Empty message="No audit events yet." />}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="bg-gray-100 text-left">
              <th className="p-2">Time</th><th className="p-2">Actor</th><th className="p-2">Action</th>
              <th className="p-2">Entity</th><th className="p-2">Details</th>
            </tr></thead>
            <tbody>
              {logs.data?.map((entry) => (
                <tr key={entry.id} className="border-t">
                  <td className="p-2 text-xs">{entry.created_at?.slice(0, 19)}</td>
                  <td className="p-2">{entry.actor_username} ({entry.actor_role})</td>
                  <td className="p-2 font-mono text-xs">{entry.action}</td>
                  <td className="p-2">{entry.entity_type} {entry.entity_id}</td>
                  <td className="p-2 text-xs text-gray-500">{entry.details ? JSON.stringify(entry.details) : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
