import uvicorn

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import load_config
from app.core.logging import init_logging
from app.api.v1.endpoints import router as v1_router
from app.services.image_analyser import ImageAnalyser


config = load_config()
init_logging(config)

img_analyser = ImageAnalyser(config.ollama)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.image_analyser = img_analyser

app.include_router(v1_router, prefix="/v1")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=config.server.host,
        port=config.server.port,
        reload=config.server.reload
    )
