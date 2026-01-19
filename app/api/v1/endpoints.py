from fastapi import APIRouter, Depends, Request, HTTPException, File, UploadFile, Form
from typing import Optional
from app.models.request import ColorsMaterialsResponse
from app.services.image_analyser import ImageAnalyser

router = APIRouter()

def get_image_analyser(request: Request) -> ImageAnalyser:
    return request.app.state.image_analyser

@router.post("/funiture/image/colors-materials", response_model=ColorsMaterialsResponse)
async def colors_materials_endpoint(
    image: UploadFile = File(...), 
    model: Optional[str] = Form(None),
    service: ImageAnalyser = Depends(get_image_analyser)
):
    # Validate image format
    if not image.content_type in ["image/jpeg", "image/jpg", "image/png"] or \
       not image.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
        raise HTTPException(status_code=400, detail="Only JPG/JPEG/PNG format is supported")
    
    # Read image contents
    try:
        contents = await image.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read image file: {str(e)}")
    
    # Process with ImageAnalyser
    colors, color_names, colors_percent, color_level, materials, styles, description = await service.analyze_content(model, contents)
    
    if color_level == -1 or materials is None or description == "":
        raise HTTPException(status_code=500, detail="Error processing content with ImageAnalyser!!")

    return ColorsMaterialsResponse(colors=colors, color_names=color_names, colors_percent=colors_percent, color_level=color_level, materials=materials, style_compatibility=styles, description=description)
