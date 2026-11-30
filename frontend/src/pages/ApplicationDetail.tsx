import { useState } from "react";
import { useParams } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ApiError, api } from "../lib/api";
import { useLiveData } from "../lib/hooks";
import type { Application } from "../lib/types";
import {
  BarChart,
  ContributionChart,
  Empty,
  ErrorBox,
  Loading,
  Meter,
  Panel,
  StatusBadge,
} from "../components/ui";

const TRANSITIONS: Record<string, string[]> = {
  Draft: ["Submitted"],
  Submitted: ["Under Review", "Documents Pending", "Eligible", "Not Eligible", "Rejected"],
  "Under Review": ["Documents Pending", "Eligible", "Not Eligible", "Shortlisted", "Rejected"],
  "Documents Pending": ["Under Review", "Eligible", "Rejected"],
  Eligible: ["Shortlisted", "Rejected", "Approved"],
  "Not Eligible": ["Rejected"],
  Shortlisted: ["Approved", "Rejected"],
  Approved: [],
  Rejected: [],
};

interface Eligibility {
  status: string;
  summary: string;
  criteria_source: string;
  failed_criteria: string[];
  checks: { label: string; threshold: unknown; actual: unknown; passed: boolean; explanation: string }[];
}

interface Prediction {
  admission_probability: number | null;
  category: string | null;
  model_name: string | null;
  model_version: string | null;
  predicted_at: string | null;
  confidence: { level: number | null; interval: number[] | null; reliability: string | null; method: string | null };
  contributions: { label: string; contribution: number; direction: string }[];
  explanation: string | null;
  explanation_method: string | null;
  out_of_distribution: { field: string; value: number; observed_range: number[] }[];
  disclaimer: string;
}

interface Profile {
  summary: string;
  subject_analysis: {
    subjects: { subject: string; score: number }[];
    consistency: number | null;
    consistency_note: string;
  };
  percentiles: Record<string, { value: number; percentile: number; dataset_median: number | null }>;
  strengths: string[];
  weaknesses: string[];
}

interface Recommendation {
  recommended: { name: string; code: string; department: string; match_score: number; seats: number }[];
  not_eligible: { name: string; reasons: string[] }[];
}

interface DocumentRow {
  id: number;
  doc_type: string;
  original_filename: string;
  status: string;
  sha256: string;
}

export default function ApplicationDetail() {
  const { id } = useParams<{ id: string }>();
  const { isStaff } = useAuth();
  const base = `/applications/${id}`;
  const application = useLiveData<Application>(base);
  const eligibility = useLiveData<Eligibility>(`${base}/eligibility`);
  const prediction = useLiveData<Prediction>(`${base}/prediction`);
  const profile = useLiveData<Profile>(`${base}/profile`);
  const recommendations = useLiveData<Recommendation>(`${base}/recommendations`);
  const history = useLiveData<{ new_status: string; changed_by: string; actor_role: string; notes: string; changed_at: string }[]>(`${base}/history`);
  const documents = useLiveData<DocumentRow[]>(`${base}/documents`);
  const requirements = useLiveData<{ required: string[]; missing: string[]; all_verified: boolean; note: string }>(`${base}/documents/requirements`);

  const [status, setStatus] = useState("");
  const [notes, setNotes] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [docType, setDocType] = useState("transcript");
  const [file, setFile] = useState<File | null>(null);
  const [academics, setAcademics] = useState({ cgpa: "", gre_score: "", toefl_score: "" });

  const refreshAll = () => {
    application.refresh();
    eligibility.refresh();
    prediction.refresh();
    profile.refresh();
    recommendations.refresh();
    history.refresh();
    documents.refresh();
    requirements.refresh();
  };

  const changeStatus = async () => {
    if (!status) return;
    setBusy(true);
    setError(null);
    try {
      await api(`/applications/${id}/status`, { method: "PUT", body: JSON.stringify({ new_status: status, notes }) });
      setMessage(`Status updated to ${status}.`);
      setStatus("");
      setNotes("");
      refreshAll();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Status update failed");
    } finally {
      setBusy(false);
    }
  };

  const uploadDocument = async () => {
    if (!file) return;
    setBusy(true);
    setError(null);
    const body = new FormData();
    body.append("doc_type", docType);
    body.append("file", file);
    try {
      await api(`/applications/${id}/documents`, { method: "POST", body });
      setMessage("Document uploaded and queued for human review.");
      setFile(null);
      refreshAll();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  };

  const updateAcademics = async () => {
    const changes: Record<string, number> = {};
    if (academics.cgpa) changes.cgpa = Number(academics.cgpa);
    if (academics.gre_score) changes.gre_score = Number(academics.gre_score);
    if (academics.toefl_score) changes.toefl_score = Number(academics.toefl_score);
    if (!Object.keys(changes).length) return;
    setBusy(true);
    setError(null);
    try {
      await api(`/applications/${id}/academics`, { method: "PUT", body: JSON.stringify(changes) });
      setMessage("Academic details updated; eligibility, prediction and merit were recalculated.");
      setAcademics({ cgpa: "", gre_score: "", toefl_score: "" });
      refreshAll();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : "Update failed");
    } finally {
      setBusy(false);
    }
  };

  if (application.loading) return <Loading />;
  if (application.error) return <ErrorBox message={application.error} />;
  if (!application.data) return <Empty message="Application not found." />;

  const app = application.data;
  const predictionData = prediction.data;
  const profileData = profile.data;

  return (
    <div>
      <div className="flex flex-wrap items-center gap-3 mb-4">
        <h1 className="page-title">{app.applicant_name}</h1>
        <StatusBadge status={app.status} />
        <span className="text-sm text-gray-500 font-mono">{app.application_code}</span>
      </div>
      {message && <div className="mb-4 p-3 rounded bg-green-50 text-green-700 text-sm">{message}</div>}
      {error && <div className="mb-4"><ErrorBox message={error} /></div>}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2">
          <Panel title="Advisory admission prediction" subtitle="Estimate from the trained model. It is not an admission guarantee.">
            {prediction.loading && <Loading />}
            {prediction.error && <ErrorBox message={prediction.error} />}
            {predictionData?.admission_probability != null ? (
              <>
                <div className="flex items-end gap-4 mb-4">
                  <span className="text-4xl font-bold">{Math.round(predictionData.admission_probability * 100)}%</span>
                  <div className="pb-2">
                    <StatusBadge status={predictionData.category ?? "Unknown"} />
                    <p className="text-xs text-gray-500 mt-1">Model {predictionData.model_version}</p>
                    <p className="text-xs text-gray-500">{predictionData.predicted_at?.replace("T", " ").slice(0, 19)} UTC</p>
                  </div>
                </div>
                <Meter value={predictionData.admission_probability * 100} />
                {predictionData.confidence.interval && (
                  <p className="text-xs text-gray-500 mt-2">
                    80% interval: {Math.round(predictionData.confidence.interval[0] * 100)}% to {Math.round(predictionData.confidence.interval[1] * 100)}%.
                    Reliability: {predictionData.confidence.reliability}. Method: {predictionData.confidence.method}.
                  </p>
                )}
                {predictionData.out_of_distribution.length > 0 && (
                  <div className="mt-3 p-3 rounded bg-amber-50 text-amber-800 text-xs">
                    Out-of-distribution inputs: {predictionData.out_of_distribution.map((item) => item.field).join(", ")}.
                    This estimate is less reliable.
                  </div>
                )}
                <div className="mt-5">
                  <h3 className="text-sm font-semibold mb-2">Why this estimate? (SHAP attributions)</h3>
                  <ContributionChart items={predictionData.contributions.map((item) => ({ label: item.label, contribution: item.contribution }))} />
                  <p className="text-xs text-gray-500 mt-3">{predictionData.explanation}</p>
                  <p className="text-xs text-gray-500 mt-2">{predictionData.disclaimer}</p>
                </div>
              </>
            ) : (
              <Empty message="No prediction is available yet." />
            )}
          </Panel>

          <Panel title="Predictive student profile" subtitle="Built from academic records, subject marks, eligibility and model output.">
            {profile.loading && <Loading />}
            {profile.error && <ErrorBox message={profile.error} />}
            {profileData && (
              <>
                <p className="text-sm text-gray-700 mb-4">{profileData.summary}</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h3 className="text-sm font-semibold mb-2">Subject performance</h3>
                    <BarChart data={profileData.subject_analysis.subjects.map((item) => ({ label: item.subject, value: item.score }))} unit="%" />
                    <p className="text-xs text-gray-500 mt-2">{profileData.subject_analysis.consistency_note}</p>
                    {profileData.subject_analysis.consistency !== null && (
                      <div className="mt-2">
                        <span className="text-xs text-gray-500">Consistency {profileData.subject_analysis.consistency}%</span>
                        <Meter value={profileData.subject_analysis.consistency} tone="positive" />
                      </div>
                    )}
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold mb-2">Reference-cohort percentiles</h3>
                    <BarChart
                      data={Object.entries(profileData.percentiles).map(([key, value]) => ({
                        label: key === "gre_score" ? "GRE" : key === "toefl_score" ? "TOEFL" : "CGPA",
                        value: Math.round(value.percentile),
                      }))}
                    />
                  </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                  <div>
                    <h3 className="text-sm font-semibold text-green-700 mb-1">Strengths</h3>
                    <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                      {profileData.strengths.map((item) => <li key={item}>{item}</li>)}
                      {!profileData.strengths.length && <li className="text-gray-400">None identified.</li>}
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-rose-700 mb-1">Weaknesses</h3>
                    <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                      {profileData.weaknesses.map((item) => <li key={item}>{item}</li>)}
                      {!profileData.weaknesses.length && <li className="text-gray-400">None identified.</li>}
                    </ul>
                  </div>
                </div>
              </>
            )}
          </Panel>
        </div>

        <div>
          <Panel title="Eligibility" subtitle={eligibility.data?.criteria_source}>
            {eligibility.loading && <Loading />}
            {eligibility.data && (
              <>
                <StatusBadge status={eligibility.data.status} />
                <p className="text-sm mt-2">{eligibility.data.summary}</p>
                <ul className="mt-3 space-y-2">
                  {eligibility.data.checks.map((check) => (
                    <li key={check.label} className="text-xs border-b pb-2">
                      <span className={check.passed ? "text-green-700" : "text-rose-700"}>
                        {check.passed ? "✓" : "✗"} {check.label}
                      </span>
                      <p className="text-gray-500">{check.explanation}</p>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </Panel>

          <Panel title="Merit" subtitle="Deterministic academic ranking; ML probability is excluded.">
            <p className="text-sm">Score: <strong>{app.merit_score ?? "—"}</strong></p>
            <p className="text-sm">Department rank: <strong>{app.merit_rank ?? "—"}</strong></p>
            {app.merit_explanation?.tie_breakers && (
              <p className="text-xs text-gray-500 mt-2">
                Tie-breakers: {app.merit_explanation.tie_breakers.join(", ")}
              </p>
            )}
          </Panel>

          <Panel title="Status history">
            {history.data?.map((item) => (
              <div key={item.changed_at} className="text-xs border-b py-2 last:border-0">
                <span className="font-medium">{item.new_status}</span> by {item.changed_by} ({item.actor_role})
                {item.notes && <span className="text-gray-500">. {item.notes}</span>}
              </div>
            ))}
            {!history.data?.length && <Empty message="No status changes recorded." />}
          </Panel>
        </div>
      </div>

      <Panel title="Course recommendations" subtitle="Based on configured programme criteria and real subject marks.">
        {recommendations.loading && <Loading />}
        {recommendations.data && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h3 className="text-sm font-semibold text-green-700 mb-2">Suitable programmes</h3>
              {recommendations.data.recommended.map((item) => (
                <div key={item.code} className="border rounded p-3 mb-2">
                  <div className="flex justify-between text-sm">
                    <span className="font-medium">{item.name}</span>
                    <span>{item.match_score}%</span>
                  </div>
                  <p className="text-xs text-gray-500">{item.department} · {item.seats} seats</p>
                  <Meter value={item.match_score} tone="positive" />
                </div>
              ))}
              {!recommendations.data.recommended.length && <Empty message="No programme meets the configured criteria." />}
            </div>
            <div>
              <h3 className="text-sm font-semibold text-rose-700 mb-2">Not eligible</h3>
              {recommendations.data.not_eligible.map((item) => (
                <div key={item.name} className="border rounded p-3 mb-2">
                  <span className="text-sm font-medium">{item.name}</span>
                  <p className="text-xs text-gray-500">{item.reasons.join("; ")}</p>
                </div>
              ))}
              {!recommendations.data.not_eligible.length && <Empty message="No exclusions." />}
            </div>
          </div>
        )}
      </Panel>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Panel title="Documents" subtitle="Authorised staff verify each file. Automatic checks cover file type and duplicates only.">
          {requirements.data && (
            <p className="text-xs mb-3">
              Required: {requirements.data.required.join(", ")}. Missing: {requirements.data.missing.join(", ") || "none"}.
            </p>
          )}
          {documents.data?.map((document) => (
            <div key={document.id} className="flex justify-between text-xs border-b py-2">
              <span>{document.doc_type}: {document.original_filename}</span>
              <StatusBadge status={document.status} />
            </div>
          ))}
          <div className="flex flex-wrap gap-2 mt-4">
            <select className="border rounded p-2 text-sm" value={docType} onChange={(e) => setDocType(e.target.value)}>
              {(requirements.data?.required ?? ["transcript", "degree_certificate", "identity_proof"]).map((kind) => (
                <option key={kind} value={kind}>{kind}</option>
              ))}
            </select>
            <input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={(e) => setFile(e.target.files?.[0] ?? null)} className="text-xs" />
            <button disabled={!file || busy} onClick={uploadDocument} className="btn btn-primary">
              Upload
            </button>
          </div>
        </Panel>

        <Panel title="Administrative actions">
          {isStaff ? (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-2">
                <select className="border rounded p-2 text-sm" value={status} onChange={(e) => setStatus(e.target.value)}>
                  <option value="">Select next status</option>
                  {(TRANSITIONS[app.status] ?? []).map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
                <button disabled={!status || busy} onClick={changeStatus} className="btn btn-primary">
                  Update status
                </button>
              </div>
              <input
                className="w-full border rounded p-2 text-sm"
                placeholder="Review notes"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
              />
            </div>
          ) : (
            <p className="text-sm text-gray-500">Only authorised reviewers can change application status.</p>
          )}
          <div className="border-t mt-4 pt-4">
            <h3 className="text-sm font-semibold mb-2">Recalculate after academic changes</h3>
            <div className="flex flex-wrap gap-2">
              <input className="border rounded p-2 text-sm w-24" placeholder="CGPA" type="number" step="any" value={academics.cgpa} onChange={(e) => setAcademics({ ...academics, cgpa: e.target.value })} />
              <input className="border rounded p-2 text-sm w-24" placeholder="GRE" type="number" step="any" value={academics.gre_score} onChange={(e) => setAcademics({ ...academics, gre_score: e.target.value })} />
              <input className="border rounded p-2 text-sm w-24" placeholder="TOEFL" type="number" step="any" value={academics.toefl_score} onChange={(e) => setAcademics({ ...academics, toefl_score: e.target.value })} />
              <button disabled={busy} onClick={updateAcademics} className="btn btn-secondary">
                Recalculate
              </button>
            </div>
          </div>
        </Panel>
      </div>
    </div>
  );
}
