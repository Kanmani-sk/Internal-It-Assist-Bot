from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.routes.health import router as health_router
from backend.routes.upload import router as upload_router
from backend.routes.chat import router as chat_router
from backend.routes.metrics import router as metrics_router
from backend.routes.auth import router as auth_router
from backend.routes.history import router as history_router
from backend.routes.feedback import router as feedback_router
from backend.models.dbSetup import init_db
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="Internal IT Assist Bot Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

# Include routers
app.include_router(health_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(metrics_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(feedback_router, prefix="/api")

# ── Serve the frontend SPA at http://127.0.0.1:8000 ──────────────────────────
_FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
_FRONTEND_INDEX = os.path.join(_FRONTEND_DIR, "index.html")

@app.get("/", include_in_schema=False)
async def serve_ui():
    return FileResponse(_FRONTEND_INDEX)

if __name__ == "__main__":
    import uvicorn
    # Make sure to run the app as:
    # python -m backend.main
    # or
    # uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
