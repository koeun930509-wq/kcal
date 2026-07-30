import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const apiClient = axios.create({ baseURL: API_BASE_URL });

// PRD §4.2 POST /api/analyze 클라이언트.
export async function analyzeFood(file) {
  const formData = new FormData();
  formData.append("image", file);
  const response = await apiClient.post("/api/analyze", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    timeout: 150000,
  });
  return response.data;
}
