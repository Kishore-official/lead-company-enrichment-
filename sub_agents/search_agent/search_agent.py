from google.adk.agents import Agent
from google.adk.tools import google_search

# Agent 1: Uses Google Search to find relevant URLs for a company.
search_agent = Agent(
    name="SearchAgent",
    model="gemini-2.5-pro",
    description="Finds high-value, authoritative URLs for a given company.",
    instruction="""
You are a Google Search specialist. Your task is to find the most relevant and reliable web pages
for a given company name and website. You are helping a follow-up agent extract 5 key business facts:

1. CEO / Founder / MD 
2. CEO / Founder / MD Email ID   
3. Company Revenue (estimated annual revenue)  
4. Head count (number of employees)  
5. Founding Year

Return only links that are **likely to contain these details**.

""",
    tools=[google_search],
) 