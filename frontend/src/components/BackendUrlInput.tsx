import { useState, useEffect } from "react";
import { useBackendUrl } from "@/hooks/useBackendUrl";
import { useHealthCheck } from "@/hooks/useHealthCheck";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CheckCircle2, XCircle, Loader2, RefreshCw } from "lucide-react";

export default function BackendUrlInput() {
  const { url, save } = useBackendUrl();
  const [draft, setDraft] = useState(url ?? "");
  const health = useHealthCheck();

  useEffect(() => { setDraft(url ?? ""); }, [url]);

  const errorMsg = health.isError ? (health.error as Error).message : "";

  let badge;
  if (!url) {
    badge = <Badge variant="outline">sin configurar</Badge>;
  } else if (health.isLoading || health.isFetching) {
    badge = <Badge variant="secondary"><Loader2 className="h-3 w-3 mr-1 animate-spin" />probando</Badge>;
  } else if (health.isError) {
    badge = (
      <Badge variant="destructive" title={errorMsg}>
        <XCircle className="h-3 w-3 mr-1" />sin conexión
      </Badge>
    );
  } else if (health.data) {
    badge = (
      <Badge className="bg-green-600 hover:bg-green-700">
        <CheckCircle2 className="h-3 w-3 mr-1" />
        conectado{health.data.prolog ? " · prolog" : ""}
      </Badge>
    );
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-2">
        <Input
          type="url"
          placeholder="https://xxxx.ngrok-free.app  o  http://localhost:8000"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          className="w-[380px]"
        />
        <Button
          onClick={() => save(draft)}
          disabled={!draft.trim() || draft.trim() === url}
          size="sm"
        >
          Save & Test
        </Button>
        {url && (
          <Button
            onClick={() => health.refetch()}
            size="sm"
            variant="ghost"
            title="Probar de nuevo"
            disabled={health.isFetching}
          >
            <RefreshCw className={`h-4 w-4 ${health.isFetching ? "animate-spin" : ""}`} />
          </Button>
        )}
        {badge}
      </div>
      {health.isError && url && (
        <p className="text-xs text-destructive max-w-[600px] truncate" title={errorMsg}>
          {errorMsg}
        </p>
      )}
    </div>
  );
}
