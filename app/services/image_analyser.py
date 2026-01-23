import base64
import json
import re
import os
import tempfile
import webcolors
import opencc
from litellm import acompletion
from loguru import logger
from app.core.config import OllamaConfig
from Pylette import extract_colors


class ImageAnalyser:
    def __init__(self, config: OllamaConfig):
        self.config = config
        self.system_prompt = self._load_system_prompt()

    def _load_system_prompt(self) -> str:
        try:
            with open(self.config.system_prompt_file, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception as e:
            logger.error(f"System prompt file error: {e}")
            return ""

    def _extract_json(self, text: str) -> dict | None:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if not match:
            logger.warning("No JSON object found in LLM response.")
            return None
        
        json_str = match.group(0)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON from LLM response: {e}")
            logger.error(f"Invalid JSON string was: {json_str}")
            return None

    def _process_pylette_colors(self, pylette_colors) -> list[str]:
        try:
            color_names = []
            for color in pylette_colors:
                #print(color.rgb)
                r = int(color.rgb[0])
                g = int(color.rgb[1])
                b = int(color.rgb[2])
                color_name = colornames.find(r, g, b)
                color_names.append(color_name)
            return color_names
        except Exception as e:
            logger.error(f"Failed to process Pylette colors: {e}")
            return []

    async def analyze_content(self, model_name: str | None, image_data: bytes):
        """
        Analyze image content using both LLM and Pylette
        
        Args:
            model_name: Optional model name override
            image_data: Raw image bytes
            
        Returns:
            Tuple of (colors, color_level, materials)
        """
        # Convert to base64 for LLM
        base64_content = base64.b64encode(image_data).decode('utf-8')
        
        # Create temporary file for Pylette
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
                tmp.write(image_data)
                temp_path = tmp.name
            
            # Analyze with Pylette
            colors = []
            # try:
            #     pylette_colors = extract_colors(temp_path, palette_size=5)
            #     colors = self._process_pylette_colors(pylette_colors)
            #     logger.info(f"Pylette extracted {len(colors)} colors")
            # except Exception as e:
            #     logger.error(f"Pylette analysis failed: {e}")
            #     colors = []
            
            # Analyze with LLM
            messages = [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{base64_content}"}
                        }
                    ]
                }
            ]
            
            try:
                use_model = self.config.model
                if model_name is not None:
                    use_model = model_name
                
                logger.info(f"Using model: {use_model}")

                response = await acompletion(
                    model=f"ollama/{use_model}",
                    messages=messages,
                    api_base=self.config.base_url,
                    temperature=self.config.temperature,
                    seed=96823778,
                    timeout=self.config.timeout
                )
                
                llm_output_str = response.choices[0].message.content
                logger.info(f"LLM raw output: {llm_output_str}")

                jobj = self._extract_json(llm_output_str)

                if jobj is None:
                    return colors, -1, None, None, ""
                
                colorNames = jobj.get("colors", [])
                for name in colorNames:
                    hexStr = ""
                    if name.lower() == "lightbeige":
                        hexStr = "#F5F5DC"
                    else:
                        hexStr = webcolors.name_to_hex(name)
                    colors.append(hexStr)
                logger.info(f"LLM extracted colors: ", colors)
                
                converter = opencc.OpenCC('s2t.json')
                description = converter.convert(jobj.get("description", ""))
                
                return colors, colorNames, jobj.get("colors_percent", []), jobj.get("color_level", -1), jobj.get("materials", None), jobj.get("style_compatibility", None), description


            except Exception as e:
                logger.error(f"LiteLLM completion error: {e}")
                return colors, -1, None, None
                
        finally:
            # Clean up temporary file
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                    logger.debug(f"Temporary file {temp_path} cleaned up")
                except Exception as e:
                    logger.error(f"Failed to clean up temporary file {temp_path}: {e}")
