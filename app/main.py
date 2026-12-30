from fastapi import FastAPI

from app.api import ask, feedback, files, health

app = FastAPI(title="AI Agent Luật Lao Động")

app.include_router(health.router)
app.include_router(ask.router)
app.include_router(feedback.router)
app.include_router(files.router)
