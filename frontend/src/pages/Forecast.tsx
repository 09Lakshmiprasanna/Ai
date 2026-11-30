import { useLiveData } from "../lib/hooks";
import { BarChart, ErrorBox, Loading, Panel } from "../components/ui";

interface DepartmentForecast {
  department: string;
  status: "available" | "insufficient_data";
  observed_periods: { period: string; applications: number }[];
  total_observed_applications: number;
  active_seats: number;
  forecast: {
    point_estimate: number;
    interval_80: number[];
    trend_per_period: number;
    method: string;
  } | null;
  seat_pressure: { forecast_exceeds_seats: boolean; estimated_gap: number | null } | null;
  reason?: string;
  limitations: string[];
}

export default function Forecast() {
  const data = useLiveData<{ departments: DepartmentForecast[]; generated_from: string }>("/admin/forecast");

  return (
    <div>
      <h1 className="page-title">Admission demand forecasting</h1>
      <p className="text-sm text-gray-500 mb-4">
        Computed only from stored application records. Forecasts are advisory and are withheld when history is insufficient.
      </p>
      {data.loading && <Loading />}
      {data.error && <ErrorBox message={data.error} />}
      {data.data?.departments.map((item) => (
        <Panel key={item.department} title={item.department} subtitle={`${item.total_observed_applications} applications observed · ${item.active_seats} active seats`}>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h3 className="text-sm font-semibold mb-2">Observed submissions</h3>
              <BarChart data={item.observed_periods.map((period) => ({ label: period.period, value: period.applications }))} />
            </div>
            <div>
              <h3 className="text-sm font-semibold mb-2">Next-period estimate</h3>
              {item.status === "insufficient_data" || !item.forecast ? (
                <div className="p-3 rounded bg-gray-100 text-sm text-gray-600">
                  <strong>Insufficient data.</strong> {item.reason}
                </div>
              ) : (
                <>
                  <p className="text-3xl font-bold">{item.forecast.point_estimate}</p>
                  <p className="text-xs text-gray-500">
                    80% interval: {item.forecast.interval_80[0]}–{item.forecast.interval_80[1]} ·
                    trend {item.forecast.trend_per_period}/period
                  </p>
                  <p className="text-sm mt-2">
                    {item.seat_pressure?.forecast_exceeds_seats
                      ? `Potential shortfall of ${item.seat_pressure.estimated_gap} seats.`
                      : "No seat shortfall indicated by this estimate."}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">{item.forecast.method}</p>
                </>
              )}
            </div>
          </div>
          <div className="mt-4 border-t pt-3">
            <h3 className="text-xs font-semibold text-gray-500 mb-1">Limitations</h3>
            <ul className="list-disc list-inside text-xs text-gray-500">
              {item.limitations.map((limitation) => <li key={limitation}>{limitation}</li>)}
            </ul>
          </div>
        </Panel>
      ))}
      {data.data?.departments.length === 0 && <Panel title="No departments"><p className="text-sm text-gray-500">No programme or application data available.</p></Panel>}
    </div>
  );
}
