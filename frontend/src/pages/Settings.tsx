import { useAuth } from "../context/AuthContext";

export default function Settings() {
  const { user } = useAuth();
  return (
    <div>
      <h1 className="page-title">Settings</h1>
      <div className="bg-white p-4 rounded shadow">
        <p><strong>Username:</strong> {user?.username}</p>
        <p><strong>Role:</strong> {user?.role}</p>
        <p><strong>Email:</strong> {user?.email}</p>
      </div>
    </div>
  );
}