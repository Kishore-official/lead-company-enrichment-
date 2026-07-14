<div align="center">

# 🏭 Company Data Enrichment Agent

### Two Google ADK agents that turn a company + website list into structured business data

[![Google ADK](https://img.shields.io/badge/Google_ADK-Agent_Framework-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://google.github.io/adk-docs/)
[![Gemini 2.5 Pro](https://img.shields.io/badge/Gemini_2.5_Pro-LLM-8E75B2?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Pandas](https://img.shields.io/badge/Pandas-Data_I%2FO-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)

[![Pipeline](https://img.shields.io/badge/Pipeline-Search_%2B_Extract-blueviolet?style=flat-square)](#pipeline)
[![Async](https://img.shields.io/badge/Runtime-Async-green?style=flat-square)](#-tech-stack)

</div>

A 2-agent [Google ADK](https://google.github.io/adk-docs/) pipeline that takes a spreadsheet of companies (name + website) and enriches each row with verified business data — CEO/founder name, company email, estimated revenue, headcount, founding year, and headquarters — sourced entirely from the company's own web presence.

## 🔗 Pipeline

| Agent | Model | What it does |
|---|---|---|
| 🔍 **SearchAgent** | Gemini 2.5 Pro + `google_search` | Finds the most authoritative URLs likely to contain leadership, revenue, and headcount info for a given company |
| 📋 **ExtractorAgent** | Gemini 2.5 Pro | Reads *only* the URLs handed to it (no live search) and extracts a strict JSON object of verified facts — returns `null` rather than guessing for anything not clearly stated |

Each company from the input file is processed through both agents in sequence, and results are appended to an output CSV.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | Google ADK (`Agent`, `Runner`, `InMemorySessionService`) |
| LLM | Gemini 2.5 Pro |
| Search | Google Search (built-in ADK tool) |
| Data I/O | pandas (CSV/Excel input and output) |
| Runtime | Python `asyncio` |

## 🚀 Getting Started

```bash
pip install google-adk pandas python-dotenv openpyxl

# Set GOOGLE_API_KEY in .env
# Point EXCEL_INPUT / CSV_OUTPUT in config.py at your files

python main.py
```

Input file must have `Company Name` and `Website` columns.

## 📬 Contact

- **Email:** arunkishore757@gmail.com
- **GitHub:** [@Kishore-official](https://github.com/Kishore-official)
