import { Link } from "react-router-dom";
import { useLiveData } from "../lib/hooks";
import { Empty, ErrorBox, Loading, Panel, StatusBadge } from "../components/ui";

interface PredictionRow {
  id: number;
  prediction_type: string;
  model_name: string;
  model_version: string | null;
  created_at: string;
  result: {
    admission_probability?: number;
    category?: string;
    confidence?: { interval?: number[] };
  };
}

export default function Predictions() {
  const predictions = useLiveData<PredictionRow[]>("/predictions");
  return (
    <div>
      <h1 className="page-title">Prediction history</h1>
      <p className="text-sm text-gray-500 mb-4">Every record was produced by the served model and stored in the database.</p>
      <Panel title="Recent predictions">
        {predictions.loading && <Loading />}
        {predictions.error && <ErrorBox message={predictions.error} />}
        {predictions.data?.length === 0 && <Empty message="No predictions recorded yet." />}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="bg-gray-100 text-left">
              <th className="p-2">ID</th><th className="p-2">Probability</th><th className="p-2">Category</th>
              <th className="p-2">Model version</th><th className="p-2">Created</th>
            </tr></thead>
            <tbody>
              {predictions.data?.map((item) => (
                <tr key={item.id} className="border-t">
                  <td className="p-2">{item.id}</td>
                  <td className="p-2">
                    {item.result?.admission_probability != null
                      ? `${Math.round(item.result.admission_probability * 100)}%`
                      : "—"}
                  </td>
                  <td className="p-2">{item.result?.category ? <StatusBadge status={item.result.category} /> : "—"}</td>
                  <td className="p-2 font-mono text-xs">{item.model_version ?? item.model_name}</td>
                  <td className="p-2 text-xs">{item.created_at?.slice(0, 19)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
      <Link to="/admission-analysis" className="text-blue-600 text-sm hover:underline">Run a new prediction →</Link>
    </div>
  );
}
