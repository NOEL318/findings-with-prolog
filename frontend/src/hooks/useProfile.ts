import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

const SELECTED_PROFILE_KEY = "moviemood.selectedProfile";

export function useSelectedProfileId() {
  const [id, setIdState] = useState<string | null>(() =>
    localStorage.getItem(SELECTED_PROFILE_KEY),
  );

  useEffect(() => {
    function onStorage(e: StorageEvent) {
      if (e.key === SELECTED_PROFILE_KEY) setIdState(localStorage.getItem(SELECTED_PROFILE_KEY));
    }
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);

  function setId(newId: string) {
    localStorage.setItem(SELECTED_PROFILE_KEY, newId);
    setIdState(newId);
  }

  return { id, setId };
}

export function useProfile(id: string | null) {
  return useQuery({
    queryKey: ["profile", id],
    queryFn: () => api.getProfile(id!),
    enabled: !!id,
  });
}
