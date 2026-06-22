import json
import os
import asyncio
from typing import List
from google import genai
from google.genai import types
from app.config import settings
from app.schemas.icp import ICP
from app.schemas.company import Company
from app.schemas.lead_score import LeadScore
from app.schemas.scored_company import ScoredCompany

class LeadScorer:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(base_dir, "prompts", "lead_scoring_prompt.txt")
        self.batch_prompt_path = os.path.join(base_dir, "prompts", "batch_lead_scoring_prompt.txt")
        self._load_prompt()
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def _load_prompt(self):
        with open(self.prompt_path, "r", encoding="utf-8") as f:
            self.base_prompt = f.read()
        with open(self.batch_prompt_path, "r", encoding="utf-8") as f:
            self.batch_prompt = f.read()

    async def score_single(self, icp: ICP, company: Company) -> ScoredCompany:
        prompt = self.base_prompt.replace("{{ICP_JSON}}", icp.model_dump_json()).replace("{{COMPANY_JSON}}", company.model_dump_json())
        
        max_retries = 5
        response_text = None
        for attempt in range(max_retries):
            try:
                response = await self.client.aio.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )
                response_text = response.text
                break
            except Exception as e:
                error_str = str(e).lower()
                if ("429" in error_str or "quota" in error_str or "exhausted" in error_str) and attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise RuntimeError(f"Failed to generate content from Gemini API: {str(e)}")

        try:
            parsed_json = json.loads(response_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON from Gemini response: {str(e)}\nResponse was: {response_text}")

        try:
            lead_score = LeadScore(**parsed_json)
            return ScoredCompany(
                company_name=company.company_name,
                score=lead_score.score,
                confidence=lead_score.confidence,
                strengths=lead_score.strengths,
                weaknesses=lead_score.weaknesses,
                reasons=lead_score.reasons
            )
        except Exception as e:
            raise ValueError(f"Validation against LeadScore schema failed: {str(e)}\nParsed JSON: {parsed_json}")

    async def score_batch(self, icp: ICP, companies: List[Company]) -> List[ScoredCompany]:
        companies_json = "[" + ",".join([c.model_dump_json() for c in companies]) + "]"
        prompt = self.batch_prompt.replace("{{ICP_JSON}}", icp.model_dump_json()).replace("{{COMPANIES_JSON}}", companies_json)
        
        max_retries = 3
        response_text = None
        for attempt in range(max_retries):
            try:
                response = await self.client.aio.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    )
                )
                response_text = response.text
                break
            except Exception as e:
                error_str = str(e).lower()
                if ("429" in error_str or "quota" in error_str or "exhausted" in error_str) and attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise RuntimeError(f"Failed to generate content from Gemini API in batch: {str(e)}")

        try:
            cleaned_text = response_text.strip()
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:]
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
            cleaned_text = cleaned_text.strip()
            
            parsed_json = json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON from Gemini batch response: {str(e)}\nResponse was: {response_text}")

        # Map back to ScoredCompany
        scored_companies_map = {}
        for item in parsed_json.get("results", []):
            try:
                sc = ScoredCompany(**item)
                scored_companies_map[sc.company_name] = sc
            except Exception as e:
                print(f"Skipping invalid batch result {item}: {e}")
        
        # Ensure all requested companies are in the output
        final_results = []
        for c in companies:
            if c.company_name in scored_companies_map:
                final_results.append(scored_companies_map[c.company_name])
            else:
                final_results.append(
                    ScoredCompany(
                        company_name=c.company_name,
                        score=0,
                        confidence=0.0,
                        strengths=[],
                        weaknesses=["Failed to generate score in batch API call"],
                        reasons=[]
                    )
                )
                
        # Sort by score descending
        final_results.sort(key=lambda x: x.score, reverse=True)
        return final_results
