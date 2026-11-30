import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useRealtime } from "../context/RealtimeContext";
import { useLiveData } from "../lib/hooks";
import type { Application, DashboardStats } from "../lib/types";
import { BarChart, Empty, ErrorBox, Loading, Panel, StatCard, StatusBadge } from "../components/ui";

export default function Dashboard() {
  const { isStaff, user } = useAuth();
  const { connection, lastEvent } = useRealtime();
  const stats = useLiveData<DashboardStats>(isStaff ? "/admin/dashboard" : null);
  const mine = useLiveData<Application[]>(isStaff ? null : "/applications");

  return (
    <div>
      <div className="flex flex-wrap items-end justify-between gap-3 mb-5">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="text-sm text-gray-500">
            Signed in as {user?.username ?? "user"}. Figures come from stored records.
          </p>
        </div>
        <span className="text-xs text-gray-500">
          {connection === "open" ? "Live connection active" : "Live connection unavailable"}
          {lastEvent && ` · last event: ${lastEvent.type}`}
        </span>
      </div>

      {isStaff ? (
        <>
          {stats.loading && <Loading />}
          {stats.error && <ErrorBox message={stats.error} />}
          {stats.data && (
            <>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
                <StatCard label="Total applications" value={stats.data.total_applications} />
                <StatCard label="New (7 days)" value={stats.data.new_last_7_days} />
                <StatCard label="Under review" value={stats.data.under_review} />
                <StatCard label="Documents pending" value={stats.data.documents_pending} />
                <StatCard label="Eligible" value={stats.data.eligible} />
                <StatCard label="Not eligible" value={stats.data.ineligible} />
                <StatCard label="Approved" value={stats.data.approved} />
                <StatCard label="Rejected" value={stats.data.rejected} />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                <Panel title="Application status" subtitle="Counts by current status">
                  <BarChart
                    data={Object.entries(stats.data.by_status).map(([label, value]) => ({ label, value }))}
                  />
                </Panel>
                <Panel title="Department-wise applications">
                  <BarChart
                    data={Object.entries(stats.data.by_department).map(([label, value]) => ({ label, value }))}
                  />
                </Panel>
                <Panel title="Advisory prediction distribution" subtitle="Categories from the served model">
                  <BarChart
                    data={Object.entries(stats.data.prediction_distribution).map(([label, value]) => ({ label, value }))}
                  />
                  <p className="text-xs text-gray-500 mt-3">
                    Predicted applications: {stats.data.prediction_coverage.predicted_applications}.
                    Mean probability: {stats.data.prediction_coverage.mean_probability ?? "not available"}.
                  </p>
                </Panel>
              </div>

              <Panel title="Application processing trend" subtitle="Monthly submitted applications">
                <BarChart
                  data={stats.data.application_trend.map((item) => ({ label: item.month, value: item.applications }))}
                />
                {!stats.data.application_trend.length && <Empty message="No submitted applications yet." />}
              </Panel>

              <div className="flex flex-wrap gap-4">
                <Link className="text-link" to="/merit">Merit rankings</Link>
                <Link className="text-link" to="/documents-review">Document review</Link>
                <Link className="text-link" to="/forecast">Demand forecast</Link>
              </div>
            </>
          )}
        </>
      ) : (
        <>
          {mine.loading && <Loading />}
          {mine.error && <ErrorBox message={mine.error} />}
          {mine.data && (
            <>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
                <StatCard label="My applications" value={mine.data.length} />
                <StatCard label="Submitted" value={mine.data.filter((item) => item.status === "Submitted").length} />
                <StatCard label="Eligible" value={mine.data.filter((item) => item.eligibility === "Eligible").length} />
                <StatCard label="Approved" value={mine.data.filter((item) => item.status === "Approved").length} />
              </div>
              <Panel title="My applications" subtitle="Status changes appear here automatically.">
                {!mine.data.length && <Empty message="You have not submitted an application yet." />}
                <div className="space-y-2">
                  {mine.data.map((item) => (
                    <div key={item.id} className="border rounded p-3 flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <p className="font-medium">{item.applicant_name} <span className="text-xs font-mono text-gray-500">{item.application_code}</span></p>
                        <p className="text-xs text-gray-500">{item.department ?? "General"}</p>
                      </div>
                      <div className="flex gap-2 items-center">
                        <StatusBadge status={item.status} />
                        <Link className="text-blue-600 hover:underline text-sm" to={`/applications/${item.id}`}>Track</Link>
                      </div>
                    </div>
                  ))}
                </div>
              </Panel>
            </>
          )}
        </>
      )}
    </div>
  );
}
