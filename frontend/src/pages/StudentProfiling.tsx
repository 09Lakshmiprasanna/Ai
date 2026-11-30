import { useState } from "react";
import { ApiError, api } from "../lib/api";
import { ErrorBox, Loading, Panel } from "../components/ui";

const FORM: Record<string, string | number> = {
  school: "GP", sex: "F", age: 17, address: "U", famsize: "GT3", Pstatus: "A", Medu: 2, Fedu: 2,
  Mjob: "other", Fjob: "other", reason: "course", guardian: "mother", traveltime: 2, studytime: 2,
  failures: 0, schoolsup: "no", famsup: "yes", paid: "no", activities: "no", nursery: "yes",
  higher: "yes", internet: "yes", romantic: "no", famrel: 4, freetime: 3, goout: 3, Dalc: 1,
  Walc: 1, health: 3, absences: 4,
};

export default function StudentProfiling() {
  const [form, setForm] = useState<Record<string, string | number>>(FORM);
  const [result, setResult] = useState<{ predicted_final_grade: number; model: string; disclaimer: string } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api<{ predicted_final_grade: number; model: string; disclaimer: string }>(
        "/student-performance/predict",
        { method: "POST", body: JSON.stringify(form) },
      );
      setResult(data);
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  const numeric = ["age", "Medu", "Fedu", "traveltime", "studytime", "failures", "famrel", "freetime", "goout", "Dalc", "Walc", "health", "absences"];

  return (
    <div>
      <h1 className="page-title">Student performance profiling</h1>
      <p className="text-sm text-gray-500 mb-4">
        Separate UCI Student Performance model. It requires the full feature set and is advisory only.
      </p>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Panel title="Student features">
          <form onSubmit={submit} className="grid grid-cols-2 gap-2">
            {Object.keys(form).map((key) => (
              <label key={key} className="block text-xs text-gray-600">
                {key}
                <input
                  className="w-full border p-1.5 rounded mt-1"
                  type={numeric.includes(key) ? "number" : "text"}
                  step="any"
                  value={form[key]}
                  onChange={(e) => setForm({
                    ...form,
                    [key]: numeric.includes(key) ? Number(e.target.value) : e.target.value,
                  })}
                />
              </label>
            ))}
            <div className="col-span-2">
              <button disabled={loading} className="btn btn-primary">
                {loading ? "Predicting…" : "Predict final grade"}
              </button>
            </div>
          </form>
          {error && <div className="mt-3"><ErrorBox message={error} /></div>}
        </Panel>
        <Panel title="Result">
          {loading && <Loading />}
          {!result && !loading && <p className="text-sm text-gray-500">Submit the feature set to see an estimate.</p>}
          {result && (
            <>
              <p className="text-3xl font-bold">{result.predicted_final_grade}</p>
              <p className="text-xs text-gray-500 mt-1">Model: {result.model}</p>
              <p className="text-xs text-gray-500 mt-3">{result.disclaimer}</p>
            </>
          )}
        </Panel>
      </div>
    </div>
  );
}
