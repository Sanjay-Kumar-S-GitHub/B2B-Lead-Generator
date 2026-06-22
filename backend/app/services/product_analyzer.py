import json
import os
from google import genai
from google.genai import types
from app.config import settings
from app.schemas.product_analysis import ProductAnalysis

class ProductAnalyzer:
    def __init__(self):
        # Determine the path to the prompt file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(base_dir, "prompts", "product_analysis_prompt.txt")
        self._load_prompt()
        
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def _load_prompt(self):
        with open(self.prompt_path, "r", encoding="utf-8") as f:
            self.base_prompt = f.read()

    async def analyze(self, product_description: str) -> ProductAnalysis:
        prompt = self.base_prompt.replace("{{PRODUCT_DESCRIPTION}}", product_description)
        
        try:
            response = await self.client.aio.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            response_text = response.text
        except Exception as e:
            raise RuntimeError(f"Failed to generate content from Gemini API: {str(e)}")

        try:
            # pyrefly: ignore [bad-argument-type]
            parsed_json = json.loads(response_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON from Gemini response: {str(e)}\nResponse was: {response_text}")

        try:
            validated_data = ProductAnalysis(**parsed_json)
            return validated_data
        except Exception as e:
            raise ValueError(f"Validation against ProductAnalysis schema failed: {str(e)}\nParsed JSON: {parsed_json}")
