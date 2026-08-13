# Executive Top News Organizer AI Agent 📰

[![Cloud Run](https://img.shields.io/badge/Deployed%20on-Cloud%20Run-blue?logo=googlecloud)](https://news-organizer-frontend-641549765789.us-east1.run.app)
[![Google ADK](https://img.shields.io/badge/Powered%20by-Google%20ADK-green?logo=google)](https://adk.dev)
[![A2UI Protocol](https://img.shields.io/badge/UI-A2UI%20v0.8-purple)](https://a2ui.org)

An intelligent, autonomous AI Agent built with the **Google Agent Development Kit (ADK)** and **Gemini 3.6-flash** that organizes, categorizes, summarizes, ranks, and presents the top news of the day in real-time.

![Executive News Organizer Demo](assets/demo.gif)

---

## 🌟 Overview & What It Does

The **Executive Top News Organizer AI Agent** acts as an AI-powered newsroom editor. It continuously monitors live RSS feeds, analyzes news impact scores, summarizes key takeaways, and formats top headlines into executive-level briefing digests and interactive **A2UI display cards**.

### Key Features

* **📰 Real-Time Live RSS Ingestion**: Ingests live news feeds from Google News across standard channels (`technology`, `business`, `world`, `science`, `health`, `sports`, `entertainment`) and dynamic keyword search topics.
* **📊 Modern Glassmorphism News Tables**: Renders headlines with impact badges (e.g. `⭐ 9.5`), source tags, publication timestamps, and bulleted key takeaways.
* **🎯 Executive Digest Generator**: Assembles multi-category daily news digests optimized for executive reading times.
* **📱 Native A2UI Card Protocol Integration**: Emits structured A2UI v0.8 cards (`Card`, `Column`, `Row`, `Text`, `Image`) for display in `adk web` and custom frontends.
* **☁️ Production Cloud Run Chat Web UI**: Includes a lightweight FastAPI proxy talking A2A protocol to Vertex AI Agent Runtime with a sleek chat interface.

---

## 🛠️ Google Cloud Tools & Architecture

This agent leverages Google Cloud's AI and data stack:

| Tool / Technology | Purpose & Integration |
|---|---|
| **Gemini 3.6-flash** | Core reasoning, summarization, and impact scoring LLM |
| **Vertex AI Agent Engine** | Serverless Agent Runtime hosting with Agent-to-Agent (A2A) protocol |
| **Vertex AI Memory Bank** | Long-term cross-session user memory & interest tracking |
| **Google Cloud Firestore** | Persistent session storage & conversation history |
| **Google Cloud Storage (GCS)** | Artifact storage for generated reports, audio, and media |
| **Vertex AI RAG Engine** | Retrieval-Augmented Generation grounding over custom document corpora |
| **Imagen Image Generation** | Generates visual news summaries & thumbnail cards |
| **A2UI (v0.8 Basic Catalog)** | Standardized UI component protocol rendered natively in chat |

---

## 🚀 Quick Start & Development

### 1. Local Playground Testing

Run the interactive ADK dev UI locally:

```bash
uv run adk web --port 8082 --allow_origins "*" --reload_agents
```

> **Note**: In `adk web`, turn **Token Streaming OFF** in the gear settings so A2UI cards render automatically.

### 2. Run Local Frontend Proxy

To run the standalone FastAPI chat proxy locally:

```bash
cd news-organizer/frontend
pip install -r requirements.txt
export AGENT_ENGINE_RESOURCE_NAME="projects/641549765789/locations/us-east1/reasoningEngines/3892464676373528576"
export AGENT_DIRECTORY="app"
python main.py  # -> http://localhost:8080
```

### 3. Deploy Frontend to Cloud Run

```bash
cd news-organizer/frontend
gcloud run deploy news-organizer-frontend \
  --source . \
  --region us-east1 \
  --allow-unauthenticated \
  --set-env-vars AGENT_ENGINE_RESOURCE_NAME="projects/641549765789/locations/us-east1/reasoningEngines/3892464676373528576",AGENT_DIRECTORY="app"
```

---

## 📁 Repository Structure

```
.
├── assets/
│   └── demo.gif          # Optimized looping demo GIF
├── news-organizer/
│   ├── app/
│   │   ├── agent.py      # Core ADK agent, tools, & A2UI schema manager
│   │   └── a2ui_utils.py # A2UI callback transformer for adk web & frontend
│   ├── frontend/
│   │   ├── main.py       # FastAPI proxy talking A2A protocol to Agent Runtime
│   │   ├── Dockerfile    # Container definition for Cloud Run
│   │   └── static/       # Built-in chat interface with A2UI card renderer
│   └── pyproject.toml    # Dependencies (a2ui-agent-sdk, google-adk)
└── README.md             # Project documentation
```

---

## 📜 License

Apache 2.0 — Built with Google Gemini & ADK.
