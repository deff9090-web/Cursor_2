from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routers import api
from app.runtime import static_dir

STATIC_DIR = static_dir()

app = FastAPI(
    title="Competitor Monitoring Assistant",
    description="Multimodal MVP for competitor text and image analysis",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router, tags=["analysis"])


@app.get("/")
async def root():
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "Competitor Monitoring API", "docs": "/docs"}


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(
        STATIC_DIR / "favicon.svg",
        media_type="image/svg+xml",
    )


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
