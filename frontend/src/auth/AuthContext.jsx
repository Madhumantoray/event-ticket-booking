import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, getToken } from "../api";

const AuthContext = createContext(null);

function storedUser() {
  if (!getToken()) return null;
  try {
    return JSON.parse(localStorage.getItem("evently_user") || "null");
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(storedUser);

  const login = useCallback(async (email, password) => {
    const result = await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    localStorage.setItem("evently_token", result.access_token);
    localStorage.setItem("evently_user", JSON.stringify(result.user));
    setUser(result.user);
    return result.user;
  }, []);

  const register = useCallback((email, password) => api("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  }), []);

  const logout = useCallback(() => {
    localStorage.removeItem("evently_token");
    localStorage.removeItem("evently_user");
    setUser(null);
  }, []);

  useEffect(() => {
    window.addEventListener("evently:unauthorized", logout);
    return () => window.removeEventListener("evently:unauthorized", logout);
  }, [logout]);

  const value = useMemo(() => ({ user, login, register, logout }), [user, login, register, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
