import { Fragment, useEffect, useState } from "react";
import { ApiError, api } from "../lib/api";
import { useLiveData } from "../lib/hooks";
import type { DashboardStats } from "../lib/types";
import { Empty, ErrorBox, Loading, Meter, Panel } from "../components/ui";

interface RankingRow {
  rank: number;
  application_code: string;
  applicant_name: string;
  merit_score: number;
  cgpa: number;
  gre_score: number;
  research: number;
  status: string;
  explanation: { components?: Record<string, { raw: number; normalised: number; weight: number; contribution: number }>; tie_breakers?: string[] };
}

export default function MeritRanking() {
  const stats = useLiveData<DashboardStats>("/admin/dashboard");
  const [department, setDepartment] = useState("");
  const [ranking, setRanking] = useState<RankingRow[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);

  const departments = Object.keys(stats.data?.by_department ?? {});

  useEffect(() => {
    if (!department && departments.length) setDepartment(departments[0]);
  }, [departments.length, department]);

  const load = async () => {
    if (!department) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api<{ ranking: RankingRow[] }>(`/admin/merit/${encodeURIComponent(department)}`);
      setRanking(result.ranking);
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Could not load ranking");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void load(); }, [department]);

  const recalculate = async () => {
    setLoading(true);
    try {
      await api(`/admin/merit/${encodeURIComponent(department)}/recalculate`, { method: "POST" });
      await load();
      stats.refresh();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Recalculation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="page-title">Dynamic merit ranking</h1>
      <Panel title="Department ranking" subtitle="Configured academic weights only; ML probability is excluded.">
        <div className="flex flex-wrap gap-2 mb-4">
          <select className="border rounded p-2 text-sm" value={department} onChange={(e) => setDepartment(e.target.value)}>
            {departments.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
          <button onClick={recalculate} disabled={loading || !department} className="btn btn-primary">
            Recalculate
          </button>
        </div>
        {loading && <Loading />}
        {error && <ErrorBox message={error} />}
        {!loading && !ranking.length && <Empty message="No eligible applications to rank in this department." />}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="bg-gray-100 text-left">
              <th className="p-2">Rank</th><th className="p-2">Applicant</th><th className="p-2">Code</th>
              <th className="p-2">Merit score</th><th className="p-2">CGPA</th><th className="p-2">GRE</th>
              <th className="p-2">Research</th><th className="p-2">Explain</th>
            </tr></thead>
            <tbody>
              {ranking.map((row) => (
                <Fragment key={row.application_code}>
                  <tr className="border-t">
                    <td className="p-2 font-bold">{row.rank}</td>
                    <td className="p-2">{row.applicant_name}</td>
                    <td className="p-2 font-mono text-xs">{row.application_code}</td>
                    <td className="p-2">{row.merit_score} <Meter value={row.merit_score} /></td>
                    <td className="p-2">{row.cgpa}</td>
                    <td className="p-2">{row.gre_score}</td>
                    <td className="p-2">{row.research ? "Yes" : "No"}</td>
                    <td className="p-2">
                      <button className="text-blue-600 text-xs" onClick={() => setExpanded(expanded === row.rank ? null : row.rank)}>
                        {expanded === row.rank ? "Hide" : "Show"}
                      </button>
                    </td>
                  </tr>
                  {expanded === row.rank && (
                    <tr className="bg-gray-50">
                      <td colSpan={8} className="p-3 text-xs">
                        {row.explanation?.components && (
                          <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                            {Object.entries(row.explanation.components).map(([key, value]) => (
                              <div key={key}>
                                <span className="font-medium">{key}</span>: {value.raw} × {value.weight} → {value.contribution}
                              </div>
                            ))}
                          </div>
                        )}
                        <p className="text-gray-500 mt-2">Tie-breakers: {row.explanation?.tie_breakers?.join(", ")}</p>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
