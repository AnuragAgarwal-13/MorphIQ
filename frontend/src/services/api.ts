import axios from "axios";

import type {
  WorkspaceRequest,
  WorkspaceResponse,
  OverviewMetrics,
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


export async function getOverview():
  Promise<OverviewMetrics> {

  const response =
    await api.get<OverviewMetrics>(
      "/analytics/overview"
    );

  return response.data;
}


export async function getAnalytics<T = unknown>(
  source: string
): Promise<T> {

  const response = await api.get<T>(
    `/analytics/${source}`
  );

  return response.data;
}


export default api;