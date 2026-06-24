# 🛢️ Sentiport Customer Feedback
A customer feedback management console for fuel logistics teams, built with FastAPI and a modern vanilla JS frontend.

## ✨ What it does
- 📝 Submit customer feedback through a clean intake form with voice input support
- 🧠 Analyze feedback sentiment, type, and urgency using Hugging Face `transformers`
- 🤖 Generate AI draft responses via Groq LLM (with local fallback)
- 🔄 Track feedback through workflow states: `new`, `in_progress`, `awaiting_customer`, `closed`
- 🚨 Detect driver-level anomalies using IsolationForest
- 📊 Provide a responsive single-page dashboard with no framework dependency
- 🔐 Support signup/login using bearer token authentication
- 🎙️ Voice input (Web Speech API) and voice output (browser speech synthesis) for accessibility

## 🏗️ Architecture
- `backend/` — FastAPI app, SQLAlchemy models, routers, NLP pipeline, LLM integration, and speech stubs
- `frontend/` — static HTML pages, shared CSS, and vanilla JS app logic
- `requirements.txt` — Python dependency list

## ⚙️ Key features
- `backend/nlp.py` uses Hugging Face `transformers` to classify sentiment and feedback type via zero-shot classification
- `backend/llm_agent.py` builds drafts via Groq (LLaMA 3) if `GROQ_API_KEY` exists, or falls back to a local template response
- `backend/routers/speech.py` exposes audio endpoints for upload/transcription (placeholder) and TTS
- `backend/routers/agents.py` exposes a basic agent chat endpoint via the same LLM helper
- `frontend/index.html` supports microphone voice input for dictation and browser speech playback for AI draft responses

## 🚀 Setup
1. Create a virtual environment and install dependencies:
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```
2. Set environment variables in a `.env` file:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/sentiport
GROQ_API_KEY=your_groq_api_key  # optional; without it the app uses local fallback text
```
SQLite is also supported: `DATABASE_URL=sqlite:///./support.db`

3. Start the backend server:
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
4. 🌐 Open the app in your browser:
- `http://localhost:8000/` — main app (sign up, submit feedback, view dashboard)
- `http://localhost:8000/dashboard` — standalone operations dashboard

## 📡 API endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/signup` | 🔑 Create a user and receive a bearer token |
| POST | `/auth/login` | 🔓 Sign in and receive a bearer token |
| POST | `/feedback` | 📨 Submit feedback and generate an AI draft response |
| GET | `/feedback` | 📋 List feedback for the current user |
| GET | `/feedback/{id}` | 🔍 Get a single feedback entry |
| PATCH | `/feedback/{id}/status` | 🔄 Move feedback through workflow states |
| PATCH | `/feedback/{id}/send-response` | ✅ Mark response as sent |
| GET | `/analytics/summary` | 📊 Return summary totals |
| GET | `/analytics/trends` | 📈 Return feedback type/status breakdown |
| GET | `/analytics/anomalies` | ⚠️ Return flagged driver anomalies |
| POST | `/speech/transcribe` | 🎤 Placeholder audio transcription endpoint |
| POST | `/speech/tts` | 🔊 Placeholder TTS endpoint |
| POST | `/agent/chat` | 💬 Agent prompt endpoint |

## 🎙️ Voice support
- **Voice input**: The feedback form includes a microphone button that uses the Web Speech API for real-time dictation directly into the textarea.
- **Voice output**: After submitting feedback, the AI draft response can be read aloud using the browser's built-in speech synthesis (Play button). 🔊
- **Backend speech stubs**: `/speech/transcribe` is ready to be wired to Whisper ASR for server-side transcription if needed.

## 📝 Notes
- ⚠️ The API prefix changed from `/complaints` to `/feedback` — update any external integrations accordingly.
- 🗑️ `backend/anomaly.py` is the active anomaly detection file. There is an unused `anomoly.py` (typo) that can be deleted.
- 🛠️ The app uses Pydantic V2 conventions (`from_attributes` instead of `orm_mode`).
- 🗄️ SQLAlchemy uses the modern `declarative_base` import from `sqlalchemy.orm`.
- 🐘 If deploying with PostgreSQL, ensure `psycopg2-binary` is installed (included in requirements).

## 🔮 Next steps
- 🎧 Wire `/speech/transcribe` to Whisper ASR or an external transcription API for server-side audio processing.
- 🔔 Add real-time notifications (WebSocket) for feedback status changes.
- 🤝 Extend the agent chat endpoint for multi-turn helpdesk workflows.