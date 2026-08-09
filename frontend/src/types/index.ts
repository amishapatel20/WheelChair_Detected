export type Vehicle = { id: string; registration_number: string; route_id: string; speed: number; occupancy: number; capacity: number; latitude: number; longitude: number; ramp_status: string; current_status: string };
export type Alert = { id: string; severity: string; recipient: string; message: string; status: string; created_at: string };
export type Assistance = { id: string; passenger_id: string; vehicle_id: string; request_type: string; status: string; created_at: string };

