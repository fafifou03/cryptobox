import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

export async function uploadEncryptedFile({ file, mode, password }) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("mode", mode);
  if (password) {
    formData.append("password", password);
  }

  const response = await api.post("/files/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

export async function getFileInfo(token) {
  const response = await api.get(`/files/${token}`);
  return response.data;
}

export async function downloadEncryptedFile(token, password) {
  return api.post(
    `/files/${token}/download`,
    { password: password || null },
    { responseType: "blob" }
  );
}

export async function loginAdmin(password) {
  const response = await api.post("/admin/login", { password });
  return response.data;
}

export async function getAdminLogs(token) {
  const response = await api.get("/admin/logs", {
    headers: { Authorization: `Bearer ${token}` },
  });
  return response.data.logs;
}

export async function extractApiError(error) {
  const fallback = "Une erreur est survenue.";

  if (!error.response) {
    return "Serveur backend indisponible. Vérifiez que FastAPI est lancé sur http://localhost:8000.";
  }

  const data = error.response.data;
  if (data instanceof Blob) {
    try {
      const text = await data.text();
      const parsed = JSON.parse(text);
      return parsed.detail || fallback;
    } catch {
      return fallback;
    }
  }

  return data?.detail || data?.message || fallback;
}

export function getDownloadedFilename(response, fallback) {
  const disposition = response.headers["content-disposition"] || "";
  const encodedMatch = disposition.match(/filename\*=UTF-8''([^;]+)/);
  if (encodedMatch?.[1]) {
    return decodeURIComponent(encodedMatch[1]);
  }
  return fallback || "cryptobox-fichier";
}
