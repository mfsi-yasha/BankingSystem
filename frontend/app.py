"""Banking System — Gradio Frontend Application."""

import os
from pathlib import Path

import gradio as gr
import httpx
from dotenv import load_dotenv

# Load .env from the project root if it exists
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://localhost:3001")


async def check_backend_health() -> str:
    """Ping the backend /health endpoint and return status.

    Note: Direct container-to-container calls bypass Nginx's root_path,
    so the endpoint is /health (not /api/health).
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{BACKEND_API_URL}/health", timeout=5.0)
            data = resp.json()
            status = data.get("status", "unknown")
            checks = data.get("checks", {})
            parts = [f"**Status:** {status}"]
            for service, state in checks.items():
                icon = "✅" if state == "up" else "⚠️"
                parts.append(f"{icon} {service}: {state}")
            return "\n".join(parts)
    except Exception as exc:
        return f"❌ Backend unreachable — `{exc}`"


# ── Gradio Interface ──────────────────────────────────────────────────────────
with gr.Blocks(
    title="Banking System",
    theme=gr.themes.Soft(),
) as app:
    gr.Markdown("# 🏦 Banking System")
    gr.Markdown("Welcome to the Banking System frontend.")

    with gr.Row():
        health_btn = gr.Button("Check Backend Health", variant="primary")
        health_output = gr.Markdown()

    health_btn.click(fn=check_backend_health, outputs=health_output)

if __name__ == "__main__":
    app.launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        server_port=int(os.getenv("GRADIO_SERVER_PORT", "3000")),
        root_path=os.getenv("GRADIO_ROOT_PATH", ""),
    )
