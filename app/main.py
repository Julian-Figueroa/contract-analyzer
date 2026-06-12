import gradio as gr
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from ui.gradio_app import ui as gradio_ui

app = FastAPI(title="Contract Analyzer")


@app.get("/health")
async def health():
    return JSONResponse({"status": "ok"})


app = gr.mount_gradio_app(app, gradio_ui, path="/ui")
