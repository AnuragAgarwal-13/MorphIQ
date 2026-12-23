import axios from "axios";

import type {
  WorkspaceRequest,
  WorkspaceResponse,
} from "../types/workspace";


const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL ||
    "http://127.0.0.1:8001/api/v1",

  timeout: 15000,

  headers: {
    "Content-Type": "application/json",
  },
});


export async function generateWorkspace(
  request: WorkspaceRequest
): Promise<WorkspaceResponse> {

  const response =
    await api.post<WorkspaceResponse>(
      "/workspace/generate",
      request
    );

  return response.data;
}


export async function getAnalytics<T = unknown>(
  source: string,
  params: Record<string, string | number> = {}
): Promise<T> {

  const response = await api.get<T>(
    `/analytics/${source}`, { params }
  );

  return response.data;
}


export default api;
