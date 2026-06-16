import logging

import gradio as gr
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.webhook import router as webhook_router
from ui.gradio_app import ui as gradio_ui

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s — %(message)s")

app = FastAPI(title="Contract Analyzer")

app.include_router(webhook_router)


@app.get("/health")
async def health():
    return JSONResponse({"status": "ok"})


app = gr.mount_gradio_app(app, gradio_ui, path="/ui")
