import { useEffect, useState } from "react";
import { BACKEND_URL_KEY, getBackendUrl, setBackendUrl } from "@/lib/api";

export function useBackendUrl() {
  const [url, setUrlState] = useState<string | null>(getBackendUrl());

  useEffect(() => {
    function onStorage(e: StorageEvent) {
      if (e.key === BACKEND_URL_KEY) setUrlState(getBackendUrl());
    }
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);

  function save(newUrl: string) {
    setBackendUrl(newUrl);
    setUrlState(getBackendUrl());
  }

  return { url, save };
}
