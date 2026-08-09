import { useEffect } from "react";
import { websocketUrl } from "../services/api";

export function useRealtime(channel: string, onMessage: () => void) {
  useEffect(() => {
    let socket: WebSocket | undefined;
    let retry: number | undefined;
    const connect = () => {
      socket = new WebSocket(websocketUrl(channel));
      socket.onmessage = onMessage;
      socket.onclose = () => { retry = window.setTimeout(connect, 2000); };
    };
    connect();
    return () => { if (retry) window.clearTimeout(retry); socket?.close(); };
  }, [channel, onMessage]);
}

