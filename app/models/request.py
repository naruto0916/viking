from pydantic import BaseModel
from typing import Dict, List, Optional

class ColorsMaterialsRequest(BaseModel):
    model: Optional[str] = None
    content: str

class ColorsMaterialsResponse(BaseModel):
    colors: List[str]
    color_names: List[str]
    colors_percent: List[int]
    color_level: int
    materials: List[str]
    style_compatibility: Dict[str, int]
    description: str
