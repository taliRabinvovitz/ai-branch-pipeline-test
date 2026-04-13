import os
import asyncio
import logging
import json
from google import genai
from google.genai import types
from schemas import Branch, BranchList
from typing import List
from fastapi import FastAPI
import uvicorn

# --- Phase 1: Configuration Management ---
CONFIG = {
    "PROJECT_ID": "tali-ai-lab",
    "LOCATION": "us-central1",
    "MODEL_ID": "gemini-2.5-flash",
    "CITIES": ["ירושלים", "תל אביב", "חיפה", "באר שבע", "מרכז"],
    "COMPANIES": ["Fox", "Aroma", "Castro", "Super-Pharm"]
}

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI()

# --- Phase 2: AI Service Layer ---
class AIService:
    def __init__(self):
        self.client = genai.Client(
            vertexai=True, 
            project=CONFIG["PROJECT_ID"], 
            location=CONFIG["LOCATION"]
        )

    async def search_city_branches(self, company: str, city: str):
        search_tool = types.Tool(google_search=types.GoogleSearch())
        prompt = f"מצא רשימה מפורטת של סניפי {company} בעיר {city}, ישראל. ציין כתובת ומקור."
        try:
            response = await self.client.aio.models.generate_content(
                model=CONFIG["MODEL_ID"],
                contents=prompt,
                config=types.GenerateContentConfig(tools=[search_tool])
            )
            sources = []
            if response.candidates[0].grounding_metadata and response.candidates[0].grounding_metadata.grounding_chunks:
                sources = [chunk.web.uri for chunk in response.candidates[0].grounding_metadata.grounding_chunks if chunk.web]
            return response.text, sources
        except Exception as e:
            logger.error(f"Search error ({company} @ {city}): {e}")
            return "", []

    async def extract_structured_data(self, raw_data: str, sources: list, company: str):
        if not raw_data: return []
        prompt = f"Extract {company} branches from: {raw_data}. Sources: {sources}"
        try:
            response = await self.client.aio.models.generate_content(
                model=CONFIG["MODEL_ID"],
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BranchList,
                )
            )
            return self._clean_branches(response.parsed.branches, company)
        except Exception as e:
            logger.error(f"Extraction error ({company}): {e}")
            return []

    def _clean_branches(self, branches: List[Branch], company: str):
        for b in branches:
            if b.reasoning is None:
                b.reasoning = "Validated and structured by AI reasoning engine"
            name_val = str(b.branch_name or "").lower()
            if not b.branch_name or name_val in ["none", "null", ""]:
                street_clean = b.address.split(',')[0] if b.address else "סניף"
                b.branch_name = f"{company} - {b.city} ({street_clean})"
        return branches

    async def deduplicate(self, branches: List[Branch], company: str):
        if len(branches) < 2: return branches
        context = "\n".join([f"- {b.branch_name}, {b.address}, {b.city}" for b in branches])
        prompt = f"""
        Merge duplicate {company} branches from the list below. 
        Rules for merging:
        1. If two entries have the same street address, merge them.
        2. If entries are in the same complex (e.g., 'Tel Aviv Port' and 'Tel Aviv Port Building 18'), merge them into one.
        3. Use the most detailed name available.
        4. Return a clean JSON in the BranchList schema.
        
        List:
        {context}
        """
        try:
            response = await self.client.aio.models.generate_content(
                model=CONFIG["MODEL_ID"],
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BranchList,
                    thinking_config=types.ThinkingConfig(include_thoughts=True)
                )
            )
            return self._clean_branches(response.parsed.branches, company)
        except Exception as e:
            logger.error(f"Deduplication error ({company}): {e}")
            return branches

# --- Phase 3: Pipeline Orchestrator ---
class PipelineOrchestrator:
    def __init__(self):
        self.ai = AIService()

    async def run_for_company(self, company: str):
        search_tasks = [self.ai.search_city_branches(company, city) for city in CONFIG["CITIES"]]
        search_results = await asyncio.gather(*search_tasks)
        all_extracted = []
        for raw_text, sources in search_results:
            extracted = await self.ai.extract_structured_data(raw_text, sources, company)
            all_extracted.extend(extracted)
        return await self.ai.deduplicate(all_extracted, company)

# --- Phase 4: Web Endpoint & File Saving ---

@app.get("/")
async def run_pipeline():
    logger.info("Pipeline Triggered. Processing data...")
    os.environ["GOOGLE_CLOUD_PROJECT"] = CONFIG["PROJECT_ID"]
    
    orchestrator = PipelineOrchestrator()
    tasks = [orchestrator.run_for_company(c) for c in CONFIG["COMPANIES"]]
    results = await asyncio.gather(*tasks)
    
    output = {CONFIG["COMPANIES"][i]: [b.model_dump() for b in results[i]] for i in range(len(results))}
    
    # כתיבת התוצאות לקובץ מקומי 
    try:
        with open("final_branches_report.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=4)
        logger.info("Results saved to final_branches_report.json successfully.")
    except Exception as e:
        logger.error(f"Failed to save file: {e}")
    
    return output

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)