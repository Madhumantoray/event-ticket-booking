const API_BASE = import.meta.env.VITE_API_URL || "/api";

export function getToken() {
  return localStorage.getItem("evently_token");
}

function errorMessage(payload, fallback) {
  const detail = payload?.detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || "Invalid input").join("; ");
  }
  return fallback;
}

export async function api(path, options = {}) {
  const headers = {
    Accept: "application/json",
    ...(options.body ? { "Content-Type": "application/json" } : {}),
    ...options.headers,
  };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  } catch {
    throw new Error("Unable to reach the server. Check that the API is running and try again.");
  }

  if (response.status === 401) {
    localStorage.removeItem("evently_token");
    localStorage.removeItem("evently_user");
    if (typeof window !== "undefined") {
      window.dispatchEvent(new Event("evently:unauthorized"));
    }
  }
  if (response.status === 204) return null;

  const raw = await response.text();
  let data = {};
  if (raw) {
    try {
      data = JSON.parse(raw);
    } catch {
      data = { detail: raw };
    }
  }

  if (!response.ok) {
    const error = new Error(errorMessage(data, `Request failed with status ${response.status}.`));
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}
