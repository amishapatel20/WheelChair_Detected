import { useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./services/api";
import { useRealtime } from "./hooks/useRealtime";
import type { Alert, Assistance, Vehicle } from "./types";
import "./styles.css";

function App() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [requests, setRequests] = useState<Assistance[]>([]);
  const [error, setError] = useState<string>();
  const load = useCallback(async () => {
    try {
      const [fleet, openAlerts, assistance] = await Promise.all([api.vehicles(), api.alerts(), api.assistance()]);
      setVehicles(fleet); setAlerts(openAlerts); setRequests(assistance); setError(undefined);
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Unable to load control center"); }
  }, []);
  useEffect(() => { void load(); }, [load]);
  useRealtime("vehicles", load); useRealtime("alerts", load); useRealtime("assistance", load);
  const active = vehicles.filter((vehicle) => vehicle.current_status === "ACTIVE").length;
  return <main>
    <header><div><p className="eyebrow">ACCESSRIDE AI</p><h1>Network Control Center</h1></div><span className="demo">DEMO / SIMULATED DATA</span></header>
    {error && <div className="error" role="alert">{error}. Start the API on port 8000, then retry. <button onClick={() => void load()}>Retry</button></div>}
    <section className="metrics">
      <Card label="Active vehicles" value={`${active}/${vehicles.length}`} />
      <Card label="Open alerts" value={String(alerts.filter((alert) => alert.status === "OPEN").length)} />
      <Card label="Assistance requests" value={String(requests.filter((request) => !["COMPLETED", "CANCELLED"].includes(request.status)).length)} />
      <Card label="Accessibility reliability" value="Demo baseline" />
    </section>
    <section className="grid">
      <article><h2>Live fleet</h2><p className="subtle">Positions update over WebSocket.</p><table><thead><tr><th>Vehicle</th><th>Route</th><th>Speed</th><th>Occupancy</th><th>Ramp</th><th>Status</th></tr></thead><tbody>{vehicles.map((v) => <tr key={v.id}><td>{v.registration_number}</td><td>{v.route_id}</td><td>{v.speed.toFixed(1)} km/h</td><td>{v.occupancy}/{v.capacity}</td><td>{v.ramp_status}</td><td><Badge text={v.current_status}/></td></tr>)}</tbody></table></article>
      <article><h2>Assistance queue</h2>{requests.length ? requests.slice(0, 6).map((request) => <div className="item" key={request.id}><div><b>{request.request_type.replaceAll("_", " ")}</b><small>Passenger {request.passenger_id}</small></div><div><Badge text={request.status}/>{request.status === "REQUESTED" && <button onClick={() => void api.acceptAssistance(request.id).then(load)}>Accept</button>}</div></div>) : <p className="empty">No active assistance requests.</p>}</article>
      <article className="wide"><h2>Alerts</h2>{alerts.length ? alerts.slice(0, 8).map((alert) => <div className="item" key={alert.id}><div><Badge text={alert.severity}/><b>{alert.message}</b></div><small>{alert.recipient} · {new Date(alert.created_at).toLocaleTimeString()}</small></div>) : <p className="empty">No alerts. The simulator will generate demo events.</p>}</article>
    </section>
  </main>;
}
function Card({label, value}: {label: string; value: string}) { return <article className="card"><small>{label}</small><strong>{value}</strong></article>; }
function Badge({text}: {text: string}) { return <span className={`badge ${text.toLowerCase()}`}>{text}</span>; }
createRoot(document.getElementById("root")!).render(<App />);

