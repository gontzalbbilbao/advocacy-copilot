# Imagen del Copiloto de TeamPulse (agente ADK + MCP de MongoDB).
# Necesita Python (agente) y Node (el servidor MongoDB MCP corre con npx).
FROM python:3.12-slim

# --- Node 20 + servidor MCP de MongoDB pre-instalado (evita descargas en runtime) ---
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates gnupg \
 && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
 && apt-get install -y --no-install-recommends nodejs \
 && npm install -g mongodb-mcp-server \
 && apt-get purge -y curl gnupg && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# --- Dependencias Python ---
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# --- Código del agente ---
COPY copiloto_teampulse ./copiloto_teampulse

# Cloud Run inyecta PORT. La UI web de ADK escucha ahí.
ENV PORT=8080
CMD ["sh", "-c", "adk web --host 0.0.0.0 --port ${PORT:-8080}"]
