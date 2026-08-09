import type { Alert, Assistance, Vehicle } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, init);
  if (!response.ok) throw new Error(`API error ${response.status}`);
  return response.json() as Promise<T>;
}
export const api = {
  vehicles: () => request<Vehicle[]>("/api/v1/vehicles"),
  alerts: () => request<Alert[]>("/api/v1/alerts"),
  assistance: () => request<Assistance[]>("/api/v1/assistance"),
  acceptAssistance: (id: string) => request<Assistance>(`/api/v1/assistance/${id}`, { method: "PATCH", headers: {"Content-Type": "application/json"}, body: JSON.stringify({status: "ACCEPTED"}) }),
};
export const websocketUrl = (channel: string) => API_URL.replace(/^http/, "ws") + `/ws/${channel}`;

