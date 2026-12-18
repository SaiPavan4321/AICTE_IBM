# 🚀 BlueprintAI – Startup Blueprint Generator

> **AI-powered startup consultant** that transforms any startup idea into a complete, production-ready business blueprint — powered by **IBM watsonx.ai** and **IBM Granite** foundation models.
---
**🌐 Live Demo:** [https://blueprint-ai-3lc1.onrender.com/](https://blueprint-ai-3lc1.onrender.com/)
---

## ✨ Features

| Module | What it generates |
|---|---|
| 🎯 Executive Summary | VC-ready 2-page company overview |
| 📊 Market Research | TAM/SAM/SOM with CAGR projections |
| 🏆 Competitor Analysis | Porter's Five Forces + competitive matrix |
| 💼 Business Model Canvas | All 9 BMC blocks + unit economics |
| 💰 Revenue & Pricing | Model comparison + monetisation roadmap |
| 📢 Marketing Strategy | Channel plan, personas, KPIs |
| 🎯 Go-To-Market Plan | First 100 customers + launch timeline |
| 📈 SWOT Analysis | SWOT + TOWS strategic matrix |
| ⚠️ Risk Assessment | Risk matrix with mitigation strategies |
| 🏛️ Government Schemes | Startup India, DPIIT, MSME, BIRAC, DST |
| ⚖️ Legal Compliance | Registration checklist + compliance guide |
| 🛠️ Tech Stack | Architecture recommendation |
| 🗺️ MVP Roadmap | 12-month phased plan |
| 💵 Financial Projections | 3-year P&L forecast |
| 🎤 Investor Pitch | 12-slide deck outline + Q&A prep |

---

## 🖥️ Screenshots

| Landing Page | AI Chat | Dashboard |
|---|---|---|
| Hero with animated gradient, glassmorphism cards | GPT-like streaming chat with prompt cards | Chart.js KPIs, score rings, roadmap |

---

## 🏗️ Project Structure

```
blueprintai/
├── app.py                        # Flask application & all routes
├── config.py                     # Centralised configuration (reads .env)
├── requirements.txt
├── .env.example                  # Copy to .env and fill credentials
│
├── modules/
│   ├── __init__.py
│   ├── agent_instructions.py     # ✏️  EDIT THIS — agent personality, prompts, rules
│   ├── agent.py                  # Agentic AI core + prompt card definitions
│   ├── watsonx_client.py         # IBM watsonx.ai SDK wrapper (streaming + sync)
│   └── export.py                 # PDF (reportlab) + DOCX (python-docx) + TXT export
│
├── templates/
│   ├── index.html                # Landing page
│   ├── chat.html                 # AI Chat page
│   └── dashboard.html            # Startup Dashboard
│
├── static/
│   ├── css/style.css             # Master stylesheet (dark/light, glassmorphism)
│   └── js/
│       ├── main.js               # Shared utilities (theme, toast, scroll)
│       ├── chat.js               # Chat UI, SSE streaming, markdown, export
│       └── dashboard.js          # Chart.js charts, KPI animations
│
└── exports/                      # Generated export files (git-ignored)
```

---

## ⚡ Quick Start

### 1. Clone / enter the project

```bash
cd blueprintai
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

```bash
cp .env.example .env
```

Open `.env` and fill in:

```
IBM_API_KEY=<your IBM Cloud API key>
IBM_PROJECT_ID=<your watsonx.ai project ID>
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
GRANITE_MODEL_ID=ibm/granite-3-3-8b-instruct
```

> 💡 Get your IBM Cloud API key at [cloud.ibm.com → Manage → Access → API Keys](https://cloud.ibm.com/iam/apikeys).  
> Get your Project ID from [dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com) → Your project → Manage → General → Project ID.

### 5. Run the application

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 🌐 Application Pages

| URL | Page |
|---|---|
| `/` | Landing page |
| `/chat` | AI Chat (streaming blueprint generator) |
| `/dashboard` | Startup Intelligence Dashboard |

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/status` | Health check + watsonx connection status |
| `POST` | `/api/chat` | Non-streaming chat |
| `POST` | `/api/chat/stream` | SSE streaming chat |
| `POST` | `/api/dashboard/metadata` | Extract startup metrics as JSON |
| `POST` | `/api/blueprint/generate` | Full blueprint (streaming) |
| `GET` | `/api/prompt-cards` | All 18 prompt card definitions |
| `POST` | `/api/export/pdf` | Export to PDF |
| `POST` | `/api/export/docx` | Export to DOCX |
| `POST` | `/api/export/chat` | Export chat history as TXT |

---

## 🎨 Customising the AI Agent

All agent behaviour is controlled from **`modules/agent_instructions.py`**. Edit it to change:

| Variable | What it controls |
|---|---|
| `AGENT_NAME` | The AI's display name |
| `AGENT_PERSONALITY` | Role description and expertise claim |
| `DOMAIN_EXPERTISE` | List of industries the agent knows |
| `STARTUP_SPECIALIZATION` | Niche focus areas |
| `RESPONSE_TONE` | `professional` / `friendly` / `formal` / `concise` |
| `REASONING_STYLE` | Step-by-step reasoning instructions |
| `RISK_ANALYSIS_RULES` | Risk rating scales and mitigation rules |
| `FUNDING_KNOWLEDGE` | Indian ecosystem funding database |
| `INDIA_ECOSYSTEM` | Indian startup stats and government programmes |
| `OUTPUT_FORMAT` | Markdown formatting rules |
| `SAFETY_RULES` | Ethics and compliance guardrails |
| `PROMPT_TEMPLATES` | All 18 detailed prompt templates (fully editable) |
| `SYSTEM_PROMPT` | Master prompt assembled from all the above |

---

## ⚙️ Configuration Reference (`.env`)

| Key | Default | Description |
|---|---|---|
| `IBM_API_KEY` | — | IBM Cloud API key (**required**) |
| `IBM_PROJECT_ID` | — | watsonx.ai project ID (**required**) |
| `IBM_WATSONX_URL` | `https://us-south.ml.cloud.ibm.com` | Regional endpoint |
| `GRANITE_MODEL_ID` | `ibm/granite-3-3-8b-instruct` | Granite model to use |
| `MAX_NEW_TOKENS` | `4096` | Max tokens per response |
| `TEMPERATURE` | `0.7` | Creativity (0.0 = deterministic, 1.0 = creative) |
| `TOP_P` | `0.9` | Nucleus sampling threshold |
| `REPETITION_PENALTY` | `1.1` | Penalise repeated phrases |
| `FLASK_DEBUG` | `False` | Enable Flask debug mode |
| `FLASK_PORT` | `5000` | HTTP port |
| `APP_COUNTRY` | `India` | Default country context |
| `APP_CURRENCY` | `INR` | Default currency |
| `APP_THEME` | `dark` | Default UI theme (`dark`/`light`) |

---

## 🤖 Supported IBM Granite Models

| Model ID | Best for |
|---|---|
| `ibm/granite-3-3-8b-instruct` | Default — best balance of speed and quality |
| `ibm/granite-3-3-2b-instruct` | Faster responses, lower cost |
| `ibm/granite-13b-chat-v2` | Longer, more detailed responses |

Change the model in `.env`:
```
GRANITE_MODEL_ID=ibm/granite-3-3-8b-instruct
```

---

## 📤 Export Formats

| Format | Library | Install |
|---|---|---|
| PDF | `reportlab` | Already in `requirements.txt` |
| DOCX | `python-docx` | Already in `requirements.txt` |
| TXT | Built-in | — |

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask 3.0
- **AI**: IBM watsonx.ai, IBM Granite (`ibm-watsonx-ai` SDK)
- **Frontend**: Bootstrap 5.3, Chart.js 4.4, marked.js, highlight.js
- **Streaming**: Server-Sent Events (SSE)
- **Export**: reportlab (PDF), python-docx (DOCX)
- **Styling**: CSS custom properties, glassmorphism, dark/light mode

---

## 🚀 Demo Mode

If IBM credentials are **not** configured, the app runs in **Demo Mode** — all pages work and responses show a formatted placeholder explaining what the real AI would generate. This lets you demo the full UI without credentials.

---

## 🔒 Security Notes

- Credentials are **never hardcoded** — always read from `.env`
- `.env` is in `.gitignore` — never commit it
- The `/api/status` endpoint returns only non-secret config fields
- All user input is escaped before rendering in the browser

---

## 📄 License

Built for IBM Internship Project Demonstration.  
Powered by **IBM watsonx.ai** and **IBM Granite** foundation models.
