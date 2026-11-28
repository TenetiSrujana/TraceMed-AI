// All calls to the FastAPI backend live here.
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(API + path, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}

export const getDocuments = () => request("/documents");

export const getSections = (id) => request(`/documents/${id}/sections`);

export function uploadPdf(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/upload", { method: "POST", body: form });
}

export const generateTestcases = (id, limit) =>
  request(`/generate/${id}?limit=${limit}`, { method: "POST" });

export const compareVersions = (oldId, newId) =>
  request(`/compare/${oldId}/${newId}`, { method: "POST" });

export const reviewRequirements = (id, limit) =>
  request(`/review/${id}?limit=${limit}`, { method: "POST" });
