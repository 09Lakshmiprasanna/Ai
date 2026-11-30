import { useLiveData } from "../lib/hooks";
import { ErrorBox, Loading, Panel } from "../components/ui";

interface MetricsResponse {
  models: Record<string, { r2: number; mae: number; rmse: number; mse: number }>;
  served_model: string;
  selection_basis: string;
}

export default function Models() {
  const metrics = useLiveData<MetricsResponse>("/models/metrics");
  const models = useLiveData<{ name: string; artifact: { served: boolean; model_version: string } | null }[]>("/models");
  const servedModel = metrics.data?.served_model;

  return (
    <div>
      <h1 className="page-title">Model performance</h1>
      {metrics.loading && <Loading />}
      {metrics.error && <ErrorBox message={metrics.error} />}
      {metrics.data && (
        <Panel title="Held-out metrics" subtitle={`${metrics.data.selection_basis}; served: ${metrics.data.served_model}`}>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="bg-gray-100 text-left">
                <th className="p-2">Model</th><th className="p-2">R²</th><th className="p-2">MAE</th><th className="p-2">RMSE</th><th className="p-2">In service</th>
              </tr></thead>
              <tbody>
                {Object.entries(metrics.data.models).map(([name, value]) => (
                  <tr key={name} className="border-t">
                    <td className="p-2 font-mono">{name}</td>
                    <td className="p-2">{value.r2.toFixed(4)}</td>
                    <td className="p-2">{value.mae.toFixed(4)}</td>
                    <td className="p-2">{value.rmse.toFixed(4)}</td>
                    <td className="p-2">{name === servedModel ? "Yes" : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      )}
      {models.data && (
        <Panel title="Artifacts on disk">
          <ul className="text-sm space-y-1">
            {models.data.map((model) => (
              <li key={model.name} className="font-mono">
                {model.name} {model.artifact?.served ? `— served (${model.artifact.model_version})` : ""}
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </div>
  );
}
