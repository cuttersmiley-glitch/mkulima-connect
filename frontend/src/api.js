export const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
export async function api(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const t = localStorage.getItem("token");
  if (t) headers.Authorization = `Bearer ${t}`;
  if (body) headers["Content-Type"] = "application/json";
  const res = await fetch(`${API}${path}`, { method, headers, body: form || (body ? JSON.stringify(body) : undefined) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data.detail || Object.entries(data).map(([k, v]) => `${k}: ${[].concat(v).join(" ")}`).join(" | ") || "Request failed";
    throw new Error(msg);
  }
  return data;
}
