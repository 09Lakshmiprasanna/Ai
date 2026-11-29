import { useState } from "react";

const API = "http://localhost:8000/api/v1";

export default function App() {
  const [form, setForm] = useState({
    gre_score: 320, toefl_score: 110, university_rating: 4,
    sop: 4.0, lor: 4.0, cgpa: 8.5, research: 1,
  });
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/predictions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      setResult(await res.json());
    } catch (e) {
      setResult({ error: String(e) });
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-3xl font-bold mb-6">Academic Admission System</h1>
      <div className="max-w-2xl bg-white p-6 rounded shadow">
        <h2 className="text-xl font-semibold mb-4">Predict Admission</h2>
        {Object.keys(form).map((k) => (
          <div key={k} className="mb-3">
            <label className="block text-sm font-medium">{k}</label>
            <input
              type="number"
              value={(form as any)[k]}
              onChange={(e) => setForm({ ...form, [k]: parseFloat(e.target.value) || 0 })}
              className="w-full border rounded px-3 py-2"
            />
          </div>
        ))}
        <button onClick={submit} disabled={loading} className="bg-blue-600 text-white px-4 py-2 rounded">
          {loading ? "Predicting..." : "Predict"}
        </button>
        {result && (
          <div className="mt-4 p-4 bg-gray-100 rounded">
            <p><strong>Probability:</strong> {result.admission_probability}</p>
            <p><strong>Outcome:</strong> {result.predicted_outcome}</p>
            <p><strong>Explanation:</strong> {result.explanation}</p>
            <p className="text-sm text-gray-500 mt-2">{result.disclaimer}</p>
          </div>
        )}
      </div>
    </div>
  );
}