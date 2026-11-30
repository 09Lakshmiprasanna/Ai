import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
const API = "http://localhost:8000/api/v1";

export default function StudentNew() {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", gre_score: 300, toefl_score: 100, university_rating: 3, sop: 3, lor: 3, cgpa: 8, research: 0 });
  const [msg, setMsg] = useState("");
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const r = await fetch(`${API}/students`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify(form) });
    if (r.ok) { setMsg("Created!"); navigate("/students"); } else setMsg("Error");
  };
  return (
    <div>
      <h1 className="page-title">New Applicant</h1>
      <form onSubmit={submit} className="bg-white p-6 rounded shadow max-w-lg">
        {Object.keys(form).map(k => (
          <div key={k} className="mb-3">
            <label className="block text-sm">{k}</label>
            <input className="w-full border p-2 rounded" value={(form as any)[k]} onChange={e => setForm({ ...form, [k]: isNaN(Number(e.target.value)) ? e.target.value : Number(e.target.value) })} />
          </div>
        ))}
        {msg && <div className="text-green-600 mb-2">{msg}</div>}
        <button className="btn btn-primary">Submit</button>
      </form>
    </div>
  );
}