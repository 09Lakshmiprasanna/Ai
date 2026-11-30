import { useCallback, useEffect, useState } from "react";
import { ApiError, api } from "./api";
import { useRealtime } from "../context/RealtimeContext";

export interface LoadState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

export function useLiveData<T>(path: string | null): LoadState<T> {
  const { revision } = useRealtime();
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [manualRevision, setManualRevision] = useState(0);

  useEffect(() => {
    if (!path) {
      setData(null);
      return;
    }
    let active = true;
    setLoading(true);
    setError(null);
    api<T>(path)
      .then((result) => {
        if (active) setData(result);
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof ApiError ? reason.message : "Unable to load data");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [path, revision, manualRevision]);

  const refresh = useCallback(() => setManualRevision((value) => value + 1), []);
  return { data, loading, error, refresh };
}
