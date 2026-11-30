import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useRealtime } from "../context/RealtimeContext";
import { useLiveData } from "../lib/hooks";

const WORKSPACE = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/applications", label: "Applications" },
  { to: "/admission-analysis", label: "Admission analysis" },
  { to: "/student-profiling", label: "Student profiling" },
  { to: "/predictions", label: "Predictions" },
];

const REFERENCE = [
  { to: "/models", label: "Models" },
  { to: "/datasets", label: "Datasets" },
  { to: "/notifications", label: "Notifications" },
];

const ADMIN = [
  { to: "/merit", label: "Merit ranking" },
  { to: "/forecast", label: "Demand forecast" },
  { to: "/documents-review", label: "Document review" },
  { to: "/audit", label: "Audit log" },
];

function NavGroup({ label, items }: { label: string; items: { to: string; label: string }[] }) {
  return (
    <div>
      <p className="px-2 text-xs text-gray-400 mb-1 mt-0 md:mt-4 first:md:mt-0">{label}</p>
      <div className="md:space-y-0.5">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `block px-2 py-1.5 rounded-sm text-sm whitespace-nowrap md:whitespace-normal ${
                isActive ? "bg-[var(--accent)] text-white" : "text-gray-200 hover:bg-white/10"
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </div>
    </div>
  );
}

export default function Layout() {
  const { user, isStaff, logout } = useAuth();
  const { connection } = useRealtime();
  const navigate = useNavigate();
  const unread = useLiveData<{ unread: number }>("/notifications/unread-count");

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <aside className="w-full md:w-52 bg-[var(--ink)] text-white p-4 shrink-0">
        <Link to="/dashboard" className="text-lg" style={{ fontFamily: "var(--font-display)" }}>Admission Intelligence</Link>
        <p className="text-xs text-gray-300 mt-1">
          <span className={`inline-block w-1.5 h-1.5 rounded-full mr-1.5 ${connection === "open" ? "bg-emerald-400" : "bg-amber-400"}`} />
          {connection === "open" ? "Live" : "Reconnecting"}
        </p>

        <nav className="flex gap-1 overflow-x-auto md:block md:overflow-visible mt-4 md:mt-5">
          <NavGroup label="Workspace" items={WORKSPACE} />
          <NavGroup label="Reference" items={REFERENCE} />
          {isStaff && <NavGroup label="Administration" items={ADMIN} />}
        </nav>

        <div className="mt-5 pt-3 border-t border-white/20">
          <p className="text-xs text-gray-300">{user?.username} ({user?.role})</p>
          <button
            onClick={() => { logout(); navigate("/login"); }}
            className="text-xs text-gray-300 hover:text-white mt-1"
          >
            Log out
          </button>
        </div>
      </aside>

      <main className="flex-1 p-5 md:p-8 min-w-0">
        <Outlet />
      </main>
    </div>
  );
}
