import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";

function Formula({ children }: { children: React.ReactNode }) {
  return (
    <code className="block bg-muted px-3 py-2 rounded my-2 text-sm overflow-x-auto">
      {children}
    </code>
  );
}

export default function Math() {
  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold">Fórmulas y notación</h1>
        <p className="text-muted-foreground">
          Acá están las expresiones formales que usa el recomendador. Si te
          interesa el detalle matemático, abrí cada sección.
        </p>
      </div>

      <Accordion type="multiple" className="w-full">
        <AccordionItem value="scoring">
          <AccordionTrigger>Cómo se calcula el puntaje de cada película — f(s, m)</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p>
              Cada candidata recibe un puntaje combinando cuatro factores. El
              orden final del top-k se hace por puntaje descendente.
            </p>
            <Formula>f(s, m) = w₁·sim(u, e_m) + w₂·rel_pref(P, m) + w₃·div(m, S) − w₄·penal_lat(t)</Formula>
            <ul className="list-disc list-inside space-y-1 text-sm">
              <li><b>sim(u, e_m)</b>: coseno entre tu vector de usuario y el embedding de la película.</li>
              <li><b>rel_pref(P, m)</b>: cuánto coincide con tus preferencias declaradas (géneros, idioma, año).</li>
              <li><b>div(m, S)</b>: variedad respecto a las películas ya elegidas en la respuesta (MMR).</li>
              <li><b>penal_lat(t)</b>: castigo cuando la latencia supera el presupuesto T.</li>
              <li><b>w₁, w₂, w₃, w₄</b>: pesos configurables (default 0.60 / 0.20 / 0.15 / 0.05). Se normalizan a sumar 1.</li>
            </ul>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="refine">
          <AccordionTrigger>Buscar por descripción — ranking puro por similitud</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p>
              Cuando escribís una consulta en texto libre (Buscar por descripción),
              el sistema codifica la frase como embedding y rankea TODO el catálogo
              por similitud, sin aplicar filtros de perfil.
            </p>
            <Formula>score(m) = (1 − β)·cos(emb(query), e_m) + β·div(m, S)</Formula>
            <p>
              <b>β</b> es el peso de diversidad (default 0.15). El resto se ignora:
              géneros, idioma y año del perfil no influyen. Las únicas exclusiones
              son las películas ya calificadas por vos (para no repetir).
            </p>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="user-vector">
          <AccordionTrigger>Cómo se construye tu vector de usuario u</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p>
              Se calcula como un promedio ponderado de los embeddings de las
              películas calificadas, usando las puntuaciones como pesos.
            </p>
            <Formula>u = Σᵢ (rᵢ · e_{"{m_i}"}) / Σᵢ rᵢ</Formula>
            <p>
              Si todavía no calificaste nada, se usa el embedding de la
              descripción de tu perfil como fallback.
            </p>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="diversity">
          <AccordionTrigger>Diversidad (MMR) — para que la lista no se repita</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p>
              <b>Maximal Marginal Relevance</b>: al elegir cada peli para el top,
              se penaliza si es muy parecida a las que ya están en la lista.
            </p>
            <Formula>div(m, S) = 1 − max_{"{s ∈ S}"} sim(e_m, e_s)</Formula>
            <p>
              S es el conjunto de películas ya seleccionadas. Una peli muy
              parecida a algo ya elegido recibe div ≈ 0; una muy diferente, div ≈ 1.
            </p>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="actions">
          <AccordionTrigger>Acciones del agente (a₁ – a₅)</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <ul className="list-disc list-inside space-y-1.5 text-sm">
              <li><b>a₁ — recomendar_topk(s, k)</b>: devuelve las k mejores candidatas según f(s, m).</li>
              <li><b>a₂ — refinar_consulta(s, q)</b>: rankea todo el catálogo por similitud al embedding de q, sin pasar por el filtro de perfil.</li>
              <li><b>a₃ — filtrar_por_preferencia(s)</b>: deja solo las películas que pasan las reglas Prolog (género, idioma, año).</li>
              <li><b>a₄ — actualizar_perfil(s, P')</b>: persiste las preferencias modificadas.</li>
              <li><b>a₅ — registrar_feedback(s, m, r)</b>: guarda una calificación r ∈ [1, 5] sobre m y reajusta u.</li>
            </ul>
            <p>
              El estado del agente es <b>s = (u, H, P, C, t)</b>: vector de usuario, historial,
              preferencias, candidatas y tiempo gastado.
            </p>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="metrics">
          <AccordionTrigger>Métricas de evaluación</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p><b>Precision@k</b> — fracción de las k recomendadas que el usuario calificaría positivo:</p>
            <Formula>Precision@k = |relevantes ∩ top_k| / k</Formula>
            <p><b>nDCG@k</b> — calidad del orden, premiando que las mejores estén arriba:</p>
            <Formula>DCG@k = Σᵢ rel_i / log₂(i + 1),   nDCG@k = DCG@k / IDCG@k</Formula>
            <p><b>Latencia p95</b> — el 95% de las consultas terminan en menos de este tiempo.</p>
            <p><b>Cobertura de catálogo</b> — fracción del catálogo que aparece al menos una vez:</p>
            <Formula>coverage = | ⋃ top_k(u) sobre todos los u | / |catálogo|</Formula>
          </AccordionContent>
        </AccordionItem>

        <AccordionItem value="prolog">
          <AccordionTrigger>Reglas Prolog (filtrado simbólico)</AccordionTrigger>
          <AccordionContent className="space-y-3 text-muted-foreground">
            <p>
              Antes de rankear, se aplica un filtro con reglas declarativas:
            </p>
            <Formula>{`acceptable(M) :- genre_match(M, P), language_ok(M, P), year_in_range(M, P), not_watched(M, P).`}</Formula>
            <p>
              Esto descarta películas que ya viste, en otro idioma, fuera del
              rango de años o sin coincidencia de género con tu perfil.
            </p>
          </AccordionContent>
        </AccordionItem>
      </Accordion>
    </div>
  );
}
