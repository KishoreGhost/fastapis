import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 12000
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      console.error("Unauthorized request. Re-authentication required.");
    }
    return Promise.reject(error);
  }
);

export async function fetchStats() {
  const response = await api.get("/audits/stats");
  return response.data;
}

export async function fetchAudits() {
  const response = await api.get("/audits");
  return response.data;
}

export async function createAudit(payload) {
  const response = await api.post("/audits", payload);
  return response.data;
}

export async function checkHealth() {
  const response = await api.get("/health");
  return response.data;
}
