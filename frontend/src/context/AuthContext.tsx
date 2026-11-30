import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken } from "../lib/api";

export interface AuthUser {
  id: number;
  username: string;
  email: string;
  role: string;
}

interface AuthState {
  token: string | null;
  user: AuthUser | null;
  isStaff: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState>({
  token: null,
  user: null,
  isStaff: false,
  login: async () => {},
  logout: () => {},
});

const STAFF_ROLES = ["admin", "admissions_officer", "counselor"];

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setToken] = useState<string | null>(getToken());
  const [user, setUser] = useState<AuthUser | null>(null);

  useEffect(() => {
    if (!token) {
      setUser(null);
      return;
    }
    let active = true;
    api<AuthUser>("/auth/me")
      .then((profile) => {
        if (active) setUser(profile);
      })
      .catch(() => {
        if (!active) return;
        localStorage.removeItem("token");
        setToken(null);
        setUser(null);
      });
    return () => {
      active = false;
    };
  }, [token]);

  const login = useCallback(async (username: string, password: string) => {
    const result = await api<{ access_token: string; role: string; username: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    localStorage.setItem("token", result.access_token);
    setToken(result.access_token);
    setUser({
      id: 0,
      username: result.username,
      email: "",
      role: result.role,
    });
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ token, user, isStaff: !!user && STAFF_ROLES.includes(user.role), login, logout }),
    [token, user, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
