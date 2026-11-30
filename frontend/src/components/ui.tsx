import type { ReactNode } from "react";

export function Panel({ title, subtitle, children }: { title: string; subtitle?: string; children: ReactNode }) {
  return (
    <section className="panel">
      <h2 className="panel-title">{title}</h2>
      {subtitle && <p className="panel-subtitle">{subtitle}</p>}
      {children}
    </section>
  );
}

export function StatCard({ label, value, hint }: { label: string; value: string | number; hint?: string }) {
  return (
    <div className="stat">
      <p className="stat-label">{label}</p>
      <p className="stat-value">{value}</p>
      {hint && <p className="stat-hint">{hint}</p>}
    </div>
  );
}

const STATUS_TONES: Record<string, string> = {
  Draft: "bg-gray-100 text-gray-700",
  Submitted: "bg-blue-50 text-blue-800",
  "Under Review": "bg-indigo-50 text-indigo-800",
  "Documents Pending": "bg-amber-50 text-amber-800",
  Eligible: "bg-emerald-50 text-emerald-800",
  "Not Eligible": "bg-red-50 text-red-800",
  Shortlisted: "bg-teal-50 text-teal-800",
  Approved: "bg-emerald-100 text-emerald-900",
  Rejected: "bg-red-100 text-red-900",
  Low: "bg-red-50 text-red-800",
  Moderate: "bg-amber-50 text-amber-800",
  High: "bg-emerald-50 text-emerald-800",
  "Very High": "bg-emerald-100 text-emerald-900",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span className={`inline-block px-2 py-0.5 rounded-sm text-xs font-semibold ${STATUS_TONES[status] ?? "bg-gray-100"}`}>
      {status}
    </span>
  );
}

export function Loading() {
  return <p className="text-sm text-gray-500 py-4" role="status">Loading…</p>;
}

export function ErrorBox({ message }: { message: string }) {
  return <div className="notice notice-bad" role="alert">{message}</div>;
}

export function Empty({ message }: { message: string }) {
  return <p className="text-sm text-gray-500 py-4">{message}</p>;
}

export function Meter({ value, max = 100, tone = "accent" }: { value: number; max?: number; tone?: "accent" | "positive" | "negative" }) {
  const width = Math.max(0, Math.min(100, (value / max) * 100));
  const color = tone === "positive" ? "bg-emerald-600" : tone === "negative" ? "bg-red-600" : "bg-[var(--accent)]";
  return (
    <div className="w-full bg-gray-100 rounded-sm h-1.5">
      <div className={`${color} h-1.5 rounded-sm`} style={{ width: `${width}%` }} />
    </div>
  );
}

export function BarChart({ data }: { data: { label: string; value: number }[] }) {
  if (!data.length || data.every((item) => item.value === 0)) {
    return <Empty message="No records in these categories yet." />;
  }
  const max = Math.max(...data.map((item) => item.value), 1);
  return (
    <div className="space-y-2">
      {data.map((item) => (
        <div key={item.label} className="grid grid-cols-[minmax(90px,140px)_1fr_auto] gap-3 items-center text-sm">
          <span className="truncate text-gray-600">{item.label}</span>
          <Meter value={item.value} max={max} />
          <span className="w-10 text-right font-medium tabular-nums">{item.value}</span>
        </div>
      ))}
    </div>
  );
}

export function ContributionChart({ items }: { items: { label: string; contribution: number }[] }) {
  if (!items.length) return <Empty message="No explanation is available for this prediction." />;
  const max = Math.max(...items.map((item) => Math.abs(item.contribution)), 0.0001);
  return (
    <div className="space-y-2">
      {items.map((item) => {
        const positive = item.contribution >= 0;
        return (
          <div key={item.label} className="grid grid-cols-[minmax(120px,180px)_1fr_auto] gap-3 items-center text-sm">
            <span className="truncate text-gray-600">{item.label}</span>
            <div className="relative h-3 border-b border-gray-200">
              <div className="absolute left-1/2 h-full w-px bg-gray-300" />
              <div
                className={`absolute h-2.5 rounded-sm ${positive ? "bg-emerald-600" : "bg-red-600"}`}
                style={
                  positive
                    ? { left: "50%", width: `${(item.contribution / max) * 50}%` }
                    : { right: "50%", width: `${(Math.abs(item.contribution) / max) * 50}%` }
                }
              />
            </div>
            <span className="w-16 text-right font-medium tabular-nums">
              {positive ? "+" : ""}{item.contribution.toFixed(3)}
            </span>
          </div>
        );
      })}
    </div>
  );
}
