# ResearchForge

**Multi-agent AI research system** — four specialized agents collaborate to search, scrape, write, and critique a research report on any topic, available both as a CLI pipeline and a Streamlit web UI.

```
Search Agent → Reader Agent → Writer Chain → Critic Chain
```

![ResearchForge UI](assets/screenshot.png)

## Overview

Given a topic, ResearchForge runs it through four stages:

1. **Search Agent** — gathers recent, reliable information about the topic from the web.
2. **Reader Agent** — picks the most relevant URLs from the search results and scrapes them for deeper content.
3. **Writer Chain** — drafts a full research report using the combined search + scraped content.
4. **Critic Chain** — reviews the draft report and returns structured feedback.

The result of each stage is collected into a shared state dict and can be inspected independently.

## Project structure

```
MAS_RESEARCH_AGENT/
├── .streamlit/
│   └── config.toml      # Streamlit theme (dark, orange accent)
├── assets/
│   └── screenshot.png    # App screenshot used in this README
├── .env                  # API keys (not committed)
├── .gitignore
├── agents.py              # Agent/chain builders: build_search_agent, build_reader_agent, writer_chain, crtic_chain
├── app.py                 # Streamlit UI ("ResearchForge")
├── pipeline.py             # CLI entry point — runs the full pipeline end-to-end
├── requirements.txt
└── tools.py                # Tools used by the agents (search, scraping, etc.)
```

## Setup

### 1. Clone and enter the project
```bash
git clone <your-repo-url>
cd MAS_RESEARCH_AGENT
```

### 2. Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the project root with the API keys your agents/tools need, for example:
```env
OPENAI_API_KEY=your_openai_key_here
TAVILY_API_KEY=your_tavily_key_here
```
> Adjust the variable names to whatever `agents.py` / `tools.py` actually expect — the above are placeholders for the common LLM + web-search combo.

## Usage

### Run from the terminal
```bash
python pipeline.py
```
You'll be prompted to enter a research topic, and each stage's output will print as it completes.

### Run the Streamlit UI
```bash
streamlit run app.py
```
This opens ResearchForge in your browser at `http://localhost:8501`, where you can:
- Enter a topic and watch each of the 4 pipeline stages update live (pending → running → done)
- View the search result, scraped content, report, and critic feedback in separate tabs
- Download the final report as a Markdown file

## Deployment

The app is ready to deploy on [Streamlit Community Cloud](https://share.streamlit.io):
1. Push this repo to GitHub (`.env` stays out of version control — already handled by `.gitignore`).
2. Sign in to Community Cloud with GitHub and click **Create app**.
3. Point it at this repo, branch, and `app.py` as the main file.
4. Add your API keys under **Advanced settings → Secrets** in TOML format.
5. Deploy — you'll get a live URL like `https://your-app-name.streamlit.app`.

## Tech stack
- **Python**
- **Streamlit** — web UI
- **LangChain / LangGraph**-style agent and chain composition (`agents.py`)
- LLM + web search/scraping tools (`tools.py`)

## Notes
- `writer_chain` and `crtic_chain` are expected to return plain string output; if they return message objects instead, update the `.content` handling in `app.py` accordingly.
- The `.streamlit/config.toml` file sets the dark theme (near-black background, orange gradient accent) used by the UI — keep it alongside `app.py` for the styling to apply.