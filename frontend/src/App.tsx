import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Applications from "./pages/Applications";
import ApplicationDetail from "./pages/ApplicationDetail";
import AdmissionAnalysis from "./pages/AdmissionAnalysis";
import StudentProfiling from "./pages/StudentProfiling";
import Predictions from "./pages/Predictions";
import Models from "./pages/Models";
import Datasets from "./pages/Datasets";
import Notifications from "./pages/Notifications";
import MeritRanking from "./pages/MeritRanking";
import Forecast from "./pages/Forecast";
import DocumentsReview from "./pages/DocumentsReview";
import AuditLog from "./pages/AuditLog";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { RealtimeProvider } from "./context/RealtimeContext";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { token } = useAuth();
  if (!token) return <Navigate to="/login" />;
  return <>{children}</>;
}

export default function App() {
  return (
    <AuthProvider>
      <RealtimeProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
            <Route index element={<Navigate to="/dashboard" />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="applications" element={<Applications />} />
            <Route path="applications/:id" element={<ApplicationDetail />} />
            <Route path="admission-analysis" element={<AdmissionAnalysis />} />
            <Route path="student-profiling" element={<StudentProfiling />} />
            <Route path="predictions" element={<Predictions />} />
            <Route path="models" element={<Models />} />
            <Route path="datasets" element={<Datasets />} />
            <Route path="notifications" element={<Notifications />} />
            <Route path="merit" element={<MeritRanking />} />
            <Route path="forecast" element={<Forecast />} />
            <Route path="documents-review" element={<DocumentsReview />} />
            <Route path="audit" element={<AuditLog />} />
          </Route>
        </Routes>
      </RealtimeProvider>
    </AuthProvider>
  );
}
