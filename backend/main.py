from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import logs, dragon, achievements, journal

app = FastAPI(title="DragonRise API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # add your deployed frontend URL here too
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(logs.router)
app.include_router(dragon.router)
app.include_router(achievements.router)
app.include_router(journal.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
