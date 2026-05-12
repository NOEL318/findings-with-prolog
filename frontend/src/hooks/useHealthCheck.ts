import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useBackendUrl } from "./useBackendUrl";

export function useHealthCheck() {
  const { url } = useBackendUrl();
  return useQuery({
    queryKey: ["health", url],
    queryFn: () => api.health(),
    enabled: !!url,
    retry: 1,
    retryDelay: 500,
    refetchInterval: 15_000,
  });
}
