import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { api, detailText } from "../lib/api";
import { ContributionChart, ErrorBox, Loading, Meter, Panel } from "../components/ui";

const API_FIELDS = ["gre_score", "toefl_score", "university_rating", "sop", "lor", "cgpa", "research"] as const;
type Field = (typeof API_FIELDS)[number];
const FORM: Record<Field, number> = {
  gre_score: 320,
  toefl_score: 110,
  university_rating: 4,
  sop: 4,
  lor: 4,
  cgpa: 8.5,
  research: 1,
};

interface PredictionResult {
  admission_probability: number;
  category: string;
  model_name: string;
  model_version: string;
  confidence: { level: number; interval: number[] | null; method: string; reliability: string };
  contributions: { label: string; contribution: number }[];
  explanation: string;
  disclaimer: string;
  out_of_distribution: { field: string }[];
}

export default function AdmissionAnalysis() {
  const { token } = useAuth();
  const [form, setForm] = useState<Record<Field, number>>(FORM);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api<PredictionResult>("/predictions", { method: "POST", body: JSON.stringify(form) });
      setResult(data);
    } catch (reason) {
      setError(detailText((reason as { detail?: unknown }).detail) || "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 className="page-title">Admission analysis</h1>
      <p className="text-sm text-gray-500 mb-4">
        Prediction from the trained model. Advisory only, not a guarantee of admission.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Panel title="Academic inputs">
          <form onSubmit={submit} className="grid grid-cols-2 gap-3">
            {API_FIELDS.map((key) => (
              <label className="block text-xs text-gray-600" key={key}>
                {key === "gre_score" ? "GRE score" : key === "toefl_score" ? "TOEFL score" : key === "university_rating" ? "University rating" : key === "sop" ? "Statement of purpose" : key === "lor" ? "Letter of recommendation" : key === "cgpa" ? "CGPA" : "Research experience"}
                <input
                  className="w-full border p-2 rounded mt-1"
                  type="number"
                  step="any"
                  value={form[key]}
                  onChange={(e) => setForm({ ...form, [key]: Number(e.target.value) })}
                />
              </label>
            ))}
            <div className="col-span-2">
              <button disabled={loading} className="btn btn-primary">
                {loading ? "Predicting…" : "Estimate"}
              </button>
            </div>
          </form>
          {error && <div className="mt-3"><ErrorBox message={error} /></div>}
        </Panel>

        <Panel title="Result" subtitle={result ? `Model ${result.model_version}` : undefined}>
          {loading && <Loading />}
          {!result && !loading && <p className="text-sm text-gray-500">Submit academic details to see an estimate.</p>}
          {result && (
            <>
              <div className="flex items-end gap-3 mb-4">
                <span className="text-4xl font-bold">{Math.round(result.admission_probability * 100)}%</span>
                <span className="pb-2 text-sm text-gray-600">{result.category}</span>
              </div>
              <Meter value={result.admission_probability * 100} />
              {result.confidence.interval && (
                <p className="text-xs text-gray-500 mt-2">
                  80% interval: {Math.round(result.confidence.interval[0] * 100)}% to {Math.round(result.confidence.interval[1] * 100)}%.
                  Method: {result.confidence.method}.
                </p>
              )}
              {result.out_of_distribution.length > 0 && (
                <p className="text-xs text-amber-700 mt-2">
                  Out-of-distribution inputs: {result.out_of_distribution.map((item) => item.field).join(", ")}
                </p>
              )}
              <h3 className="text-sm font-semibold mt-5 mb-2">Contributing factors (SHAP)</h3>
              <ContributionChart items={result.contributions} />
              <p className="text-xs text-gray-600 mt-3">{result.explanation}</p>
              <p className="text-xs text-gray-500 mt-2">{result.disclaimer}</p>
            </>
          )}
        </Panel>
      </div>
    </div>
  );
}
