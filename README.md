# Contract Analyzer

AI-powered NDA and service contract analyzer. Upload a PDF, get a structured risk assessment across key clauses — with follow-up Q&A via WhatsApp.

## What it does

- Extracts and evaluates key clauses: compensation, termination, liability, IP ownership, non-compete
- Assigns risk levels (LOW / MEDIUM / HIGH) per clause and overall
- Delivers analysis via a local web UI and a WhatsApp chatbot (Twilio)
- Supports follow-up questions about the analyzed contract

## UI Preview

![Contract Analyzer UI](<docs/contract analyzer - UI.png>)

## Architecture

```
User (WhatsApp)
    ↓ sends PDF
Twilio WhatsApp Sandbox
    ↓ POST (form-encoded)
FastAPI  /webhook/whatsapp
    → returns 200 immediately
    → BackgroundTask: download PDF → extract text → LLM analysis → reply via Twilio REST API
    → BackgroundTask (follow-up): RAG over stored contract → reply
```

For local development, the same analysis pipeline is exposed via a Gradio UI at `localhost:8000/ui`.

## Stack

| Layer                | Technology                         |
| -------------------- | ---------------------------------- |
| LLM                  | OpenAI `gpt-4o-mini` via LangChain |
| PDF extraction       | pypdf                              |
| Vector store (RAG)   | ChromaDB (in-memory per session)   |
| Web framework        | FastAPI + uvicorn                  |
| WhatsApp integration | Twilio                             |
| Local UI             | Gradio                             |

## Project structure

```
contract-analyzer/
├── app/
│   ├── main.py                  # FastAPI app; mounts Gradio at /ui
│   ├── config.py                # Typed settings from .env
│   ├── api/
│   │   └── webhook.py           # POST /webhook/whatsapp
│   ├── services/
│   │   ├── contract_analyzer.py # LCEL chain → structured LLM output
│   │   ├── pdf_extractor.py     # PDF download + text extraction
│   │   ├── rag_service.py       # Per-session vectorstore + Q&A
│   │   └── whatsapp_sender.py   # Twilio message sender
│   ├── models/
│   │   └── contract.py          # Pydantic models: ContractAnalysis, SessionState
│   └── session/
│       └── store.py             # In-memory session store with TTL
├── ui/
│   └── gradio_app.py            # Local testing UI
└── scripts/
    └── test_analysis.py         # CLI: analyze a local PDF
```

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env  # then fill in OPENAI_API_KEY and Twilio credentials

# 3. Run the server
uvicorn app.main:app --reload --port 8000

# 4. Open the local UI
open http://localhost:8000/ui
```

### Environment variables

| Variable                 | Description                                                 |
| ------------------------ | ----------------------------------------------------------- |
| `OPENAI_API_KEY`         | OpenAI API key                                              |
| `LLM_MODEL`              | Model name (default: `gpt-4o-mini`)                         |
| `EMBEDDING_MODEL`        | Embedding model (default: `text-embedding-3-small`)         |
| `CHROMA_PERSIST_DIR`     | ChromaDB persistence directory                              |
| `CHROMA_COLLECTION_NAME` | Collection name (default: `contract_analyzer`)              |
| `TWILIO_ACCOUNT_SID`     | Twilio account SID                                          |
| `TWILIO_AUTH_TOKEN`      | Twilio auth token                                           |
| `TWILIO_WHATSAPP_FROM`   | Twilio WhatsApp number (e.g. `whatsapp:+14155238886`)       |
| `APP_BASE_URL`           | Public URL for Twilio webhook validation (ngrok URL in dev) |

## Development status

- [x] Phase 1 — Core analysis engine (LangChain chain, structured output, PDF extraction)
- [x] Phase 2 — FastAPI server + Gradio local UI
- [x] Phase 3 — Twilio webhook (receive WhatsApp messages/PDFs, reply via REST API)
- [x] Phase 4 — RAG follow-up Q&A over the analyzed contract

## Testing the analysis pipeline locally

```bash
python scripts/test_analysis.py path/to/contract.pdf
```

## WhatsApp integration (Phase 3)

1. Create a [Twilio account](https://www.twilio.com) and activate the WhatsApp sandbox
2. Fill in `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `APP_BASE_URL` in `.env`
3. Start ngrok: `ngrok http 8000`
4. Set the sandbox webhook in the Twilio console to `https://<id>.ngrok.io/webhook/whatsapp`
5. Send the sandbox join phrase from your test phone
6. Send a PDF — the bot replies with the analysis within ~15 seconds
