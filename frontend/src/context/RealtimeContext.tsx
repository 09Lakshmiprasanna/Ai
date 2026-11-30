import { createContext, useContext, useEffect, useMemo, useRef, useState } from "react";
import { API_BASE, getToken } from "../lib/api";

export interface RealtimeEvent {
  type: string;
  timestamp?: string;
  [key: string]: unknown;
}

interface RealtimeState {
  connection: "offline" | "connecting" | "open";
  events: RealtimeEvent[];
  revision: number;
  lastEvent: RealtimeEvent | null;
}

const RealtimeContext = createContext<RealtimeState>({
  connection: "offline",
  events: [],
  revision: 0,
  lastEvent: null,
});

function socketUrl(token: string): string {
  const base = API_BASE.replace(/^http/, "ws");
  return `${base}/ws?token=${encodeURIComponent(token)}`;
}

export function RealtimeProvider({ children }: { children: React.ReactNode }) {
  const [connection, setConnection] = useState<RealtimeState["connection"]>("offline");
  const [events, setEvents] = useState<RealtimeEvent[]>([]);
  const [revision, setRevision] = useState(0);
  const [lastEvent, setLastEvent] = useState<RealtimeEvent | null>(null);
  const token = getToken();
  const attempts = useRef(0);

  useEffect(() => {
    if (!token) {
      setConnection("offline");
      return;
    }
    let disposed = false;
    let socket: WebSocket | null = null;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const connect = () => {
      if (disposed) return;
      setConnection("connecting");
      socket = new WebSocket(socketUrl(token));
      socket.onopen = () => {
        attempts.current = 0;
        setConnection("open");
      };
      socket.onmessage = (message) => {
        try {
          const event = JSON.parse(String(message.data)) as RealtimeEvent;
          if (event.type === "connected") return;
          setEvents((current) => [event, ...current].slice(0, 50));
          setLastEvent(event);
          setRevision((value) => value + 1);
        } catch {
          // Ignore malformed frames rather than breaking the connection.
        }
      };
      socket.onclose = () => {
        if (disposed) return;
        setConnection("offline");
        attempts.current = Math.min(attempts.current + 1, 6);
        timer = setTimeout(connect, Math.min(1000 * 2 ** attempts.current, 30000));
      };
      socket.onerror = () => socket?.close();
    };

    connect();
    return () => {
      disposed = true;
      if (timer) clearTimeout(timer);
      socket?.close();
    };
  }, [token]);

  const value = useMemo(
    () => ({ connection, events, revision, lastEvent }),
    [connection, events, revision, lastEvent],
  );
  return <RealtimeContext.Provider value={value}>{children}</RealtimeContext.Provider>;
}

export const useRealtime = () => useContext(RealtimeContext);
