import ProfileSelector from "@/components/ProfileSelector";
import { useBackendUrl } from "@/hooks/useBackendUrl";
import { useHealthCheck } from "@/hooks/useHealthCheck";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";

export default function Home() {
  const { url } = useBackendUrl();
  const health = useHealthCheck();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">MovieMood</h1>
        <p className="text-muted-foreground">
          Te recomendamos películas según tus gustos. Elegí un perfil y empezá.
        </p>
      </div>

      {!url && (
        <Alert variant="destructive">
          <AlertTitle>Falta la URL del backend</AlertTitle>
          <AlertDescription>
            Pégala arriba (campo Backend URL). Ejemplo: <code>http://localhost:8000</code> o tu URL de ngrok.
          </AlertDescription>
        </Alert>
      )}

      {url && health.isError && (
        <Alert variant="destructive">
          <AlertTitle>Backend no responde</AlertTitle>
          <AlertDescription>
            Verifica que el backend esté corriendo y que la URL sea correcta.
          </AlertDescription>
        </Alert>
      )}

      <div>
        <h2 className="text-xl font-semibold mb-3">Elegí un perfil</h2>
        <ProfileSelector />
      </div>
    </div>
  );
}
