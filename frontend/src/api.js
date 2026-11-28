// All calls to the FastAPI backend live here.
export const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(API + path, options);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}

export const getDocuments = () => request("/documents");

export const getSections = (id) => request(`/documents/${id}/sections`);

export const getTraceability = (id) => request(`/documents/${id}/traceability`);

// Plain link, so the browser downloads the file
export const traceabilityCsvUrl = (id) => `${API}/documents/${id}/traceability.csv`;

export const loadDemo = () => request("/demo", { method: "POST" });

export function uploadPdf(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/upload", { method: "POST", body: form });
}

export function generateTestcases(id, { limit, sectionId } = {}) {
  const params = new URLSearchParams();
  if (limit) params.set("limit", limit);
  if (sectionId) params.set("section_id", sectionId);
  return request(`/generate/${id}?${params}`, { method: "POST" });
}

export const reviewRequirements = (id, limit) =>
  request(`/review/${id}?limit=${limit}`, { method: "POST" });

export const compareVersions = (oldId, newId) =>
  request(`/compare/${oldId}/${newId}`, { method: "POST" });
