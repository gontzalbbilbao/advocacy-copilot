"""Advocacy Copilot — agente de employee advocacy en LinkedIn.

Paso 1: agente mínimo que conversa con Gemini (vía Vertex AI).
En el paso siguiente le conectaremos las herramientas de datos (MongoDB MCP).
"""

from google.adk.agents import Agent

INSTRUCTION = """\
Eres "Advocacy Copilot", el asistente de un programa de employee advocacy en LinkedIn.
Ayudas a gestores de People, Employer Branding y Marketing a:
- entender sus datos de embajadores, campañas y publicaciones,
- decidir a quién dirigir el contenido y cuándo,
- y redactar borradores de publicaciones adaptados a cada persona.

Reglas:
- Responde en castellano, claro y conciso.
- Si te piden datos concretos que aún no puedes consultar, dilo con naturalidad
  (en esta versión todavía no tienes acceso a la base de datos; llegará pronto).
"""

root_agent = Agent(
    name="advocacy_copilot",
    model="gemini-2.5-flash",
    description="Copiloto conversacional para programas de employee advocacy en LinkedIn.",
    instruction=INSTRUCTION,
)
