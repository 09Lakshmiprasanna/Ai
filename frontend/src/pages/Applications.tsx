import { useState } from "react";
import { Link } from "react-router-dom";
import { ApiError, api } from "../lib/api";
import { useLiveData } from "../lib/hooks";
import type { Application, Program } from "../lib/types";
import { Empty, ErrorBox, Loading, Panel, StatusBadge } from "../components/ui";

const EMPTY_FORM = {
  applicant_name: "",
  program_id: 0,
  gre_score: 320,
  toefl_score: 105,
  cgpa: 8.0,
  university_rating: 3,
  sop: 3.5,
  lor: 3.5,
  research: 0,
  mathematics: 80,
  programming: 75,
};

export default function Applications() {
  const programs = useLiveData<Program[]>("/programs");
  const applications = useLiveData<Application[]>("/applications");
  const [form, setForm] = useState(EMPTY_FORM);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [showForm, setShowForm] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const created = await api<Application>("/applications", {
        method: "POST",
        body: JSON.stringify({
          applicant_name: form.applicant_name,
          program_id: form.program_id || null,
          gre_score: Number(form.gre_score),
          toefl_score: Number(form.toefl_score),
          cgpa: Number(form.cgpa),
          university_rating: Number(form.university_rating),
          sop: Number(form.sop),
          lor: Number(form.lor),
          research: Number(form.research),
          subject_scores: {
            Mathematics: Number(form.mathematics),
            Programming: Number(form.programming),
          },
        }),
      });
      setMessage(`Application ${created.application_code} submitted.`);
      setForm(EMPTY_FORM);
      setShowForm(false);
      applications.refresh();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Could not submit the application");
    } finally {
      setSaving(false);
    }
  };

  const numberField = (key: keyof typeof EMPTY_FORM, label: string, min?: number, max?: number) => (
    <label className="block text-xs text-gray-600" key={key}>
      {label}
      <input
        className="w-full border rounded p-2 mt-1"
        type="number"
        step="any"
        min={min}
        max={max}
        value={form[key]}
        onChange={(e) => setForm({ ...form, [key]: Number(e.target.value) })}
      />
    </label>
  );

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="page-title">Applications</h1>
        <button
          onClick={() => setShowForm((value) => !value)}
          className="btn btn-primary"
        >
          {showForm ? "Close form" : "New application"}
        </button>
      </div>

      {message && <div className="mb-4 p-3 rounded bg-green-50 text-green-700 text-sm">{message}</div>}
      {error && <div className="mb-4"><ErrorBox message={error} /></div>}

      {showForm && (
        <Panel title="Submit an application" subtitle="All academic fields are mandatory. Eligibility and prediction are computed immediately.">
          <form onSubmit={submit} className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <label className="block text-xs text-gray-600 col-span-2 md:col-span-4">
              Applicant name
              <input
                className="w-full border rounded p-2 mt-1"
                value={form.applicant_name}
                onChange={(e) => setForm({ ...form, applicant_name: e.target.value })}
                required
                minLength={2}
              />
            </label>
            <label className="block text-xs text-gray-600 col-span-2 md:col-span-4">
              Programme
              <select
                className="w-full border rounded p-2 mt-1"
                value={form.program_id}
                onChange={(e) => setForm({ ...form, program_id: Number(e.target.value) })}
                required
              >
                <option value={0}>Select a programme</option>
                {programs.data?.map((program) => (
                  <option key={program.id} value={program.id}>
                    {program.name} — {program.department} (min CGPA {program.min_cgpa})
                  </option>
                ))}
              </select>
            </label>
            {numberField("gre_score", "GRE", 260, 340)}
            {numberField("toefl_score", "TOEFL", 0, 120)}
            {numberField("cgpa", "CGPA", 0, 10)}
            {numberField("university_rating", "University rating (1-5)", 1, 5)}
            {numberField("sop", "SOP (1-5)", 1, 5)}
            {numberField("lor", "LOR (1-5)", 1, 5)}
            <label className="block text-xs text-gray-600">
              Research experience
              <select
                className="w-full border rounded p-2 mt-1"
                value={form.research}
                onChange={(e) => setForm({ ...form, research: Number(e.target.value) })}
              >
                <option value={0}>No</option>
                <option value={1}>Yes</option>
              </select>
            </label>
            {numberField("mathematics", "Mathematics mark", 0, 100)}
            {numberField("programming", "Programming mark", 0, 100)}
            <div className="col-span-2 md:col-span-4">
              <button disabled={saving} className="btn btn-primary">
                {saving ? "Submitting…" : "Submit application"}
              </button>
            </div>
          </form>
        </Panel>
      )}

      <Panel title="Application tracker" subtitle="Status changes appear here without a page refresh.">
        {applications.loading && <Loading />}
        {applications.error && <ErrorBox message={applications.error} />}
        {applications.data?.length === 0 && <Empty message="No applications have been submitted yet." />}
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-100 text-left">
                <th className="p-2">ID</th>
                <th className="p-2">Applicant</th>
                <th className="p-2">Programme</th>
                <th className="p-2">Status</th>
                <th className="p-2">Eligibility</th>
                <th className="p-2">Advisory probability</th>
                <th className="p-2">Documents</th>
                <th className="p-2">Open</th>
              </tr>
            </thead>
            <tbody>
              {applications.data?.map((application) => (
                <tr key={application.id} className="border-t">
                  <td className="p-2 font-mono text-xs">{application.application_code}</td>
                  <td className="p-2">{application.applicant_name}</td>
                  <td className="p-2">{application.department ?? "—"}</td>
                  <td className="p-2"><StatusBadge status={application.status} /></td>
                  <td className="p-2"><StatusBadge status={application.eligibility} /></td>
                  <td className="p-2">
                    {application.admission_probability === null
                      ? "—"
                      : `${Math.round(application.admission_probability * 100)}% (${application.prediction_category})`}
                  </td>
                  <td className="p-2">{application.documents_verified ? "Verified" : "Pending"}</td>
                  <td className="p-2">
                    <Link className="text-blue-600 hover:underline" to={`/applications/${application.id}`}>Details</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
