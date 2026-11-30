import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { Link } from "react-router-dom";
const API = "http://localhost:8000/api/v1";

export default function Students() {
  const { token } = useAuth();
  const [students, setStudents] = useState<any[]>([]);
  useEffect(() => {
    fetch(`${API}/students`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.json()).then(setStudents).catch(() => setStudents([]));
  }, [token]);

  return (
    <div>
      <h1 className="page-title">Students</h1>
      <Link to="/students/new" className="btn btn-primary mb-4">New Applicant</Link>
      {students.length === 0 ? <p className="text-gray-500 mt-4">No students yet.</p> : (
        <table className="w-full bg-white rounded shadow mt-4">
          <thead><tr className="bg-gray-100"><th className="p-2 text-left">Name</th><th className="p-2 text-left">CGPA</th><th className="p-2 text-left">GRE</th></tr></thead>
          <tbody>{students.map((s: any) => <tr key={s.id} className="border-t"><td className="p-2">{s.name}</td><td className="p-2">{s.cgpa}</td><td className="p-2">{s.gre_score}</td></tr>)}</tbody>
        </table>
      )}
    </div>
  );
}