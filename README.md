# KANZ Internal IT Assist Bot (Production Version)

An enterprise-grade, offline-first RAG (Retrieval-Augmented Generation) assistant powered by **Llama-3 (Ollama)** and **FAISS**.

## 🏗️ Architecture Overview

```mermaid
graph TD
    User((User)) <--> Frontend[React Premium UI]
    Frontend <--> Backend[FastAPI Backend]
    Backend <--> Auth[JWT Auth Service]
    Backend <--> RAG[RAG Integration Module]
    RAG <--> FAISS[(FAISS Vector DB)]
    RAG <--> LLM[Local Ollama: Llama-3]
    Backend <--> DB[(SQLite: History & Feedback)]
```

### Key Components
- **Frontend**: Single-file React application with Tailwind CSS, Framer Motion, and Markdown support.
- **Backend**: FastAPI with Uvicorn, structured logging, and JWT authentication via `pydantic-settings`.
- **AI Stack**: SentenceTransformers (all-MiniLM-L6-v2) for embeddings, FAISS for vector search.
- **Storage**: SQLite for chat history, feedback persistence, and audit logging.

---

## 🚀 Deployment & Setup

### 1. Prerequisites
- **Python 3.10+**
- **Ollama** installed and running locally with the `llama3` model (for production).
- **Docker** (optional, for containerized deployment).

### 2. Configuration (.env)
Copy the example environment file and configure your secrets:
```powershell
cp .env.example .env
```
Default configuration favors a local real Ollama instance. For **Demo/Mock mode**, set `OLLAMA_BASE_URL=http://127.0.0.1:11435`.

### 3. Local Installation
```powershell
# Install backend dependencies
pip install -r backend/requirements.txt

# Option A: Start Real Ollama
ollama serve
ollama pull llama3

# Option B: Start Mock Ollama (for testing/demo)
python mock_ollama.py

# Run the backend
python -m backend.main
```

### 4. Running with Docker (Hybrid Strategy)
The system supports a full-stack deployment including the Mock LLM for demo purposes.
```powershell
# Deploy everything (Backend + Mock LLM)
docker-compose up --build
```
> [!TIP]
> To connect the Backend to a **real Ollama** instance running on your host machine while in Docker, update your `.env` to:
> `OLLAMA_BASE_URL=http://host.docker.internal:11434`

---

### 5. Default Credentials (Demo)
For initial access and system testing, use the following account:
- **Admin Username**: `admin`
- **Admin Password**: `IT-Assist-2026`
- **Admin ID (`sub`)**: `admin`

---

## 🔐 Security & Persistence
- **JWT Authentication**: All sensitive routes (`/chat`, `/history`, `/metrics`) require a valid Bearer Token.
- **Environment Isolation**: Sensitive keys are never hardcoded and must be provided via `.env`.
- **Audit Logging**: Every query and response is logged with a timestamp and operator ID.
- **Feedback Loop**: Integrated "Helpful/Not Helpful" buttons to continuously track system performance.

## 🛠️ Configuration
Configurations are managed via `backend/core/config.py` using Pydantic.
- `OLLAMA_BASE_URL`: URL to your Ollama instance.
- `SECRET_KEY`: Used for JWT signing.
- `DATABASE_URL`: Path to the SQLite storage.

---
© 2026 KANZ Enterprise IT Solutions | Confidential & Proprietary
