# KANZ IT Assist Bot: Technical Documentation

This document provides a comprehensive technical overview of the **Internal IT Assist Bot**, detailing its architecture, API structure, data models, and operational logic.

---

## 1. System Architecture

The IT Assist Bot is built on a **RAG (Retrieval-Augmented Generation)** architecture, ensuring that the AI's responses are strictly grounded in internal corporate documentation.

### 🏗️ High-Level Interaction
```mermaid
graph TD
    User((User)) <--> Frontend[React Premium UI]
    Frontend <--> Backend[FastAPI Backend]
    Backend <--> Auth[JWT Auth Service]
    Backend <--> RAG[RAG Integration Module]
    RAG <--> FAISS[(FAISS Vector DB)]
    RAG <--> LLM[Ollama / Mock LLM]
    Backend <--> DB[(SQLite: logs & history)]
```

### Component Roles
- **Frontend**: A standalone React application (SPA) using Tailwind for styling and Framer Motion for animations. It communicates with the backend via REST APIs using JWT for authentication.
- **Backend (FastAPI)**: Orchestrates the business logic, handles security, and coordinates between the vector store and the LLM.
- **RAG Integration**: The core engine that retrieves relevant document chunks based on semantic similarity.
- **Mock LLM**: A specialized simulator for development that mimics the Llama-3 API, ensuring the system remains functional even without a real GPU-backed Ollama instance.

---

## 2. The RAG Pipeline

The Retrieval-Augmented Generation process follows a strict 6-step lifecycle for every user query:

1.  **Ingestion**: User sends a query via the `/api/chat` endpoint.
2.  **Embedding Generation**: The query is converted into a 384-dimensional vector using the `all-MiniLM-L6-v2` SentenceTransformer.
3.  **Semantic Search**: FAISS (Facebook AI Similarity Search) performs an L2-distance search across the local document index.
4.  **Context Assembly**: The top-k (default: 5) most relevant document chunks are retrieved and ranked.
5.  **Prompt Injection**: A specialized RAG prompt is built, combining the user's question with the retrieved corporate context.
6.  **LLM Generation**: The prompt is sent to the LLM (real Ollama or Mock) to generate a grounded, professional response.

---

## 3. API Reference

All requests must include a valid JWT Bearer Token in the `Authorization` header after a successful login.

| Endpoint | Method | Description | Auth |
| :--- | :--- | :--- | :--- |
| `/api/auth/login` | `POST` | Authenticates user and returns JWT. | No |
| `/api/auth/me` | `GET` | Returns current user profile. | Yes |
| `/api/chat` | `POST` | Processes user query via RAG. | Yes |
| `/api/upload-doc` | `POST` | Indexes PDF/TXT into FAISS. | Yes |
| `/api/history` | `GET` | Retrieves user's chat history. | Yes |
| `/api/metrics` | `GET` | System health and usage statistics. | Yes |
| `/api/feedback` | `POST` | Logs user rating (👍/👎) for a response. | Yes |

---

## 4. Data Models & Storage

### 🗄️ SQLite Database (Audit & History)
Used for tracking interactions and user feedback. Schema defined via SQLAlchemy:

- **`chat_history`**:
    - `id` (int, PK)
    - `username` (string)
    - `query` (text)
    - `response` (text)
    - `confidence_score` (float)
    - `timestamp` (datetime)

- **`feedback`**:
    - `id` (int, PK)
    - `chat_id` (int, FK)
    - `rating` (string: 'up'\|'down')
    - `timestamp` (datetime)

### 🧠 Vector Store (FAISS)
- **Model**: `all-MiniLM-L6-v2` (SentenceTransformers).
- **Index Type**: `IndexFlatL2`.
- **Dimension**: 384.
- **Persistence**: Saved periodically as `faiss.index` and `metadata.pkl`.

---

## 5. Default Credentials (Demo)

For initial access and system testing, use the following hard-coded administrative account:

| Attribute | Value |
| :--- | :--- |
| **Admin Name** | `admin` |
| **Admin Password** | `IT-Assist-2026` |
| **Admin ID (`sub`)** | `admin` |

---

## 6. Security & Configuration

### Authentication Lifecycle
1.  **Login**: User provides credentials. Backend verifies against `auth.py` logic.
2.  **Token Issuance**: A JWT is signed using the `SECRET_KEY` and the `HS256` algorithm.
3.  **Verification**: Every subsequent request is intercepted to check the `sub` claim and token expiration.

### Environment Management
The system utilizes `.env` files to ensure environmental isolation.
- `OLLAMA_BASE_URL`: URL for the LLM service.
- `SECRET_KEY`: Critical secret for signing tokens.
- `DATABASE_URL`: URI for the SQLite store.

---

## 6. Deployment Strategy

### Hybrid LLM Support
The project supports a dual-mode deployment:
- **Production**: Connects to a real **Ollama** server running `llama3`.
- **Demo/Mock**: Uses the **Mock LLM** service (port 11435) which reconstructs answers using the RAG-injected context.

### Docker Orchestration
The `docker-compose.yml` file defines a two-service stack:
1.  **`backend`**: The FastAPI application.
2.  **`mock-llm`**: The simulator (optional for production but recommended for testing).

---
© 2026 KANZ Enterprise IT Solutions | Confidential & Proprietary
