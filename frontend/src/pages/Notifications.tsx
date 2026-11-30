import { useState } from "react";
import { ApiError, api } from "../lib/api";
import { useLiveData } from "../lib/hooks";
import { Empty, ErrorBox, Loading, Panel } from "../components/ui";

interface Notification {
  id: number;
  type: string;
  title: string;
  message: string;
  application_id: number | null;
  is_read: boolean;
  created_at: string;
}

export default function Notifications() {
  const notifications = useLiveData<Notification[]>("/notifications");
  const [error, setError] = useState<string | null>(null);

  const mark = async (id?: number) => {
    try {
      await api(id ? `/notifications/${id}/read` : "/notifications/read-all", { method: "POST" });
      notifications.refresh();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Could not update notifications");
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="page-title">Notifications</h1>
        <button onClick={() => mark()} className="text-sm text-blue-600 hover:underline">Mark all as read</button>
      </div>
      {error && <div className="mb-4"><ErrorBox message={error} /></div>}
      <Panel title="Activity feed" subtitle="Delivered instantly over the live connection and persisted for later.">
        {notifications.loading && <Loading />}
        {notifications.error && <ErrorBox message={notifications.error} />}
        {notifications.data?.length === 0 && <Empty message="No notifications yet." />}
        <div className="space-y-2">
          {notifications.data?.map((item) => (
            <div key={item.id} className={`border rounded p-3 ${item.is_read ? "bg-white" : "bg-blue-50"}`}>
              <div className="flex justify-between gap-2">
                <span className="font-medium text-sm">{item.title}</span>
                <span className="text-xs text-gray-500">{item.created_at?.slice(0, 19)}</span>
              </div>
              <p className="text-sm text-gray-700 mt-1">{item.message}</p>
              <p className="text-xs text-gray-500 mt-1">{item.type}</p>
              {!item.is_read && (
                <button onClick={() => mark(item.id)} className="mt-2 text-xs text-blue-600 hover:underline">Mark as read</button>
              )}
            </div>
          ))}
        </div>
      </Panel>
    </div>
  );
}
