from pydantic import BaseModel
import json
from pathlib import Path

class ServerConfig(BaseModel):
    host: str
    port: int
    reload: bool
    log_level: str

class OllamaConfig(BaseModel):
    timeout: int
    base_url: str
    model: str
    temperature: float
    system_prompt_file: str

class LoggingConfig(BaseModel):
    level: str
    format: str
    file_path: str

class Config(BaseModel):
    server: ServerConfig
    ollama: OllamaConfig
    logging: LoggingConfig

def load_config(path: str = "config.json") -> Config:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return Config(**raw)
