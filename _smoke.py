import asyncio, sys
from google.adk.runners import InMemoryRunner
from google.genai import types
from copiloto_teampulse.agent import root_agent

def log(m): print(m, flush=True)

async def main():
    r = InMemoryRunner(agent=root_agent, app_name="cp")
    s = await r.session_service.create_session(app_name="cp", user_id="u1")
    q = "¿Cuántas personas embajadoras activas hay? ¿Quién tiene más puntos?"
    log("enviando pregunta...")
    text=[]
    async for ev in r.run_async(user_id="u1", session_id=s.id,
                                new_message=types.Content(role="user", parts=[types.Part(text=q)])):
        if ev.content and ev.content.parts:
            for p in ev.content.parts:
                if getattr(p,"function_call",None): log(f"  -> llama MCP: {p.function_call.name}")
                if getattr(p,"function_response",None): log(f"  <- respuesta MCP recibida")
                if getattr(p,"text",None): text.append(p.text)
    log("RESPUESTA FINAL: " + "".join(text).strip()[:600])

try:
    asyncio.run(asyncio.wait_for(main(), timeout=150))
except asyncio.TimeoutError:
    log("TIMEOUT")
except Exception as e:
    log(f"ERROR: {type(e).__name__}: {e}")
