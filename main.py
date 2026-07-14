import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, List

import pandas as pd
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from config import CSV_OUTPUT, EXCEL_INPUT
from sub_agents.extractor_agent.extractor_agent import extractor_agent
from sub_agents.search_agent.search_agent import search_agent

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# ----------------------------------------------------------------------
# Load environment variables
# ----------------------------------------------------------------------
load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in environment variables.")


# ----------------------------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------------------------
def load_input(path: str) -> pd.DataFrame:
    """Loads a CSV or Excel file into a pandas DataFrame."""
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    if ext in {".xlsx", ".xls"}:
        return pd.read_excel(path, engine="openpyxl")
    raise ValueError(f"Unsupported file format: {ext}")


def parse_json_from_text(text: str) -> Any:
    """Strips markdown fences and parses a JSON string."""
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = stripped.split("\n", 1)[1] if "\n" in stripped else ""
        if stripped.endswith("```"):
            stripped = stripped.rsplit("```", 1)[0]
    return json.loads(stripped)


# ----------------------------------------------------------------------
# MAIN ASYNC WORKFLOW
# ----------------------------------------------------------------------
async def process_leads() -> None:
    """Main function to load, process, and save lead data."""
    print("Starting lead processing…")
    try:
        df = load_input(EXCEL_INPUT)
        print(f"Loaded {len(df)} rows from {EXCEL_INPUT}")
    except Exception as e:
        print(f"❌ Failed to load input file: {e}")
        return

    enriched: list[dict] = []

    # ADK plumbing for both agents
    search_session_service = InMemorySessionService()
    search_runner = Runner(
        agent=search_agent,
        app_name="search_app",
        session_service=search_session_service,
    )
    extractor_session_service = InMemorySessionService()
    extractor_runner = Runner(
        agent=extractor_agent,
        app_name="extractor_app",
        session_service=extractor_session_service,
    )

    for idx, row in df.iterrows():
        company_name = row.get("Company Name")
        website = row.get("Website")
        if not company_name or not website:
            print(f"⚠️ Row {idx + 2}: missing company name or website – skipped.")
            continue

        print(f"→ Enriching {company_name}…")
        urls: List[str] = []

        # Step 1: Run Search Agent to get URLs
        try:
            print("   - Step 1: Searching for URLs…")
            search_session = await search_session_service.create_session(
                app_name="search_app", user_id=f"search_{idx}"
            )
            prompt = f"Find URLs for company '{website}'"
            content = types.Content(role="user", parts=[types.Part(text=prompt)])

            async for event in search_runner.run_async(
                user_id=search_session.user_id,
                session_id=search_session.id,
                new_message=content,
            ):
                if event.is_final_response() and event.content and event.content.parts:
                    url_data = parse_json_from_text(event.content.parts[0].text)
                    if (
                        isinstance(url_data, dict)
                        and "urls" in url_data
                        and isinstance(url_data["urls"], list)
                    ):
                        urls = url_data["urls"]
                        print(f"   - Found {len(urls)} URLs.")
                    else:
                        print("   - Warning: Search agent did not return a valid URL list.")

        except Exception as err:
            print(f"   - ❌ Search failed for {company_name}: {err}")
            continue  # Skip to next company if search fails

        if not urls:
            print("   - No URLs found, skipping extraction.")
            continue

        # Step 2: Run Extractor Agent with URLs
        try:
            print("   - Step 2: Extracting data from URLs…")
            extractor_session = await extractor_session_service.create_session(
                app_name="extractor_app", user_id=f"extract_{idx}"
            )
            prompt = (
                f"Company: {company_name}\n"
                f"Website: {website}\n"
                "Use only these sources:\n" + "\n".join(urls) + "\n\n"
                "Extract the requested JSON data."
            )
            content = types.Content(role="user", parts=[types.Part(text=prompt)])

            async for event in extractor_runner.run_async(
                user_id=extractor_session.user_id,
                session_id=extractor_session.id,
                new_message=content,
            ):
                if event.is_final_response() and event.content and event.content.parts:
                    data = parse_json_from_text(event.content.parts[0].text)
                    data["company_name"] = company_name
                    data["website"] = website
                    enriched.append(data)
                    print(f"   ✔ {company_name} enriched.")

        except Exception as err:
            print(f"   - ❌ Extraction failed for {company_name}: {err}")

    if enriched:
        try:
            pd.DataFrame(enriched).to_csv(CSV_OUTPUT, index=False)
            print(f"\n✅ Saved {len(enriched)} enriched records to {CSV_OUTPUT}")
        except Exception as e:
            print(f"❌ Could not write CSV: {e}")
    else:
        print("\nNo data was enriched.")


# ----------------------------------------------------------------------
if __name__ == "__main__":
    asyncio.run(process_leads())