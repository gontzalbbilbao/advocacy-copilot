# Despliegue (Cloud Run) — pendiente, ejecutar al presentar

> ⚠️ **No desplegar público hasta la presentación.** Mientras tanto se prueba en local con
> `adk web`. Cuando se publique, hay que vigilar seguridad y coste (ver más abajo).

Proyecto GCP: `team-pulse-497607` · Región sugerida: `europe-southwest1` (o `us-central1`).

## 1. Guardar el connection string de Atlas en Secret Manager (una vez)
```bash
gcloud secrets create MDB_MCP_CONNECTION_STRING --project team-pulse-497607 \
  --replication-policy=automatic
# Pega el connection string cuando lo pida (o usa --data-file=-):
printf '%s' 'mongodb+srv://USUARIO:PASSWORD@cluster0.xxxxx.mongodb.net/?appName=Cluster0' \
  | gcloud secrets versions add MDB_MCP_CONNECTION_STRING --project team-pulse-497607 --data-file=-

# Permitir a la service account de Cloud Run leer el secreto:
gcloud secrets add-iam-policy-binding MDB_MCP_CONNECTION_STRING --project team-pulse-497607 \
  --member="serviceAccount:531759304749-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## 2. Construir y subir la imagen
```bash
gcloud builds submit --tag europe-southwest1-docker.pkg.dev/team-pulse-497607/teampulse/copiloto-agente:latest \
  --project team-pulse-497607
```
(Usa el repositorio Artifact Registry `teampulse` ya existente.)

## 3a. Desplegar PRIVADO (recomendado hasta el momento de presentar)
Requiere autenticación → nadie puede usarlo sin permiso. Para probarlo tú: `gcloud run services proxy`.
```bash
gcloud run deploy copiloto-agente \
  --image europe-southwest1-docker.pkg.dev/team-pulse-497607/teampulse/copiloto-agente:latest \
  --region europe-southwest1 --project team-pulse-497607 \
  --no-allow-unauthenticated \
  --min-instances=0 --max-instances=2 --concurrency=10 --cpu=1 --memory=1Gi \
  --set-env-vars=GOOGLE_GENAI_USE_VERTEXAI=TRUE,GOOGLE_CLOUD_PROJECT=team-pulse-497607,GOOGLE_CLOUD_LOCATION=us-central1 \
  --set-secrets=MDB_MCP_CONNECTION_STRING=MDB_MCP_CONNECTION_STRING:latest
```

## 3b. Hacerlo PÚBLICO (solo para la ventana de evaluación de los jueces)
```bash
gcloud run services add-iam-policy-binding copiloto-agente \
  --region europe-southwest1 --project team-pulse-497607 \
  --member=allUsers --role=roles/run.invoker
```
Para volver a privado tras la evaluación:
```bash
gcloud run services remove-iam-policy-binding copiloto-agente \
  --region europe-southwest1 --project team-pulse-497607 \
  --member=allUsers --role=roles/run.invoker
```

## ⚠️ Cold start del MCP durante la evaluación
El servidor MCP (`npx mongodb-mcp-server`) arranca en frío con cada instancia nueva; la PRIMERA
consulta puede dar **timeout** (verificado en local: 1er intento falla, 2º va). Con `min-instances=0`,
el primer query de un juez tras un periodo idle puede fallar y dar mala impresión. **Recomendación
para la ventana de jueces (22 jun – 6 jul): desplegar con `--min-instances=1`** para mantener una
instancia caliente. Coste acotado por `--max-instances=2`. Tras la evaluación, volver a `0`.

## Controles de seguridad y coste
- **`--max-instances=2`** y **`--concurrency=10`**: techo de gasto aunque reciba muchas peticiones.
- **`--min-instances=0`**: escala a cero (no paga si nadie lo usa).
- **Alertas de presupuesto** en GCP (Billing → Budgets & alerts).
- El **coste real** lo marca Gemini (tokens). Para una demo es mínimo, pero el límite de instancias acota el peor caso.
- Datos en Atlas son **ficticios** (demo), así que el acceso público durante la evaluación no expone datos reales.
- Tras la evaluación, **volver a privado** (3b inverso) o borrar el servicio:
  `gcloud run services delete copiloto-agente --region europe-southwest1 --project team-pulse-497607`
