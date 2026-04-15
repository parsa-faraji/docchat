# DocChat Pro

A production-grade, multi-user document Q&A platform. Upload documents, chat with them using natural language, and get streaming AI responses grounded in your data.

Built to master every core LlamaIndex concept — from basic RAG to agents to workflows — while demonstrating full-stack product engineering skills.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14+, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, async |
| AI/RAG | LlamaIndex, OpenAI API |
| Document Parsing | LlamaParse |
| Vector Store | ChromaDB |
| Database | SQLite (users, sessions, docs) |
| Streaming | Server-Sent Events (SSE) |

## Architecture

```
+----------------------------------+
|        Next.js Frontend          |
|  Upload UI / Chat UI / Dashboard |
+---------------+------------------+
                | HTTP + SSE
+---------------v------------------+
|         FastAPI Backend          |
|  /upload  /chat  /documents      |
+--------+-------------+----------+
         |             |
+--------v------+  +---v----------+
| LlamaIndex    |  |  SQLite DB   |
| RAG Pipeline  |  |  users, docs |
| Agents        |  |  sessions    |
| Workflows     |  |              |
+--------+------+  +--------------+
         |
+--------v------+
|   ChromaDB    |
|  (vectors)    |
+---------------+
```

## Project Structure

```
03 DocChatPro/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point, CORS, route registration
│   │   ├── config.py            # Settings, API keys, model config
│   │   ├── routers/
│   │   │   ├── upload.py        # POST /upload — accept files, parse, index
│   │   │   ├── chat.py          # POST /chat — query docs, stream responses
│   │   │   ├── documents.py     # GET/DELETE /documents — manage uploaded docs
│   │   │   └── auth.py          # Auth endpoints (Layer 7)
│   │   ├── rag/
│   │   │   ├── indexer.py       # Chunking, embedding, storing in ChromaDB
│   │   │   ├── retriever.py     # Retrieval strategies (vector, hybrid, auto-merge)
│   │   │   ├── agent.py         # Agentic RAG — multi-doc reasoning with tools
│   │   │   └── workflows.py     # LlamaIndex Workflows — ingestion + query pipelines
│   │   ├── parsing/
│   │   │   └── parser.py        # LlamaParse integration for PDF/DOCX
│   │   └── models/
│   │       └── database.py      # SQLite models (users, documents, sessions)
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── page.tsx             # Landing page — upload documents
│   │   ├── documents/page.tsx   # Document list — view, inspect, delete
│   │   ├── chat/page.tsx        # Chat interface — stream answers, citations
│   │   ├── compare/page.tsx     # Side-by-side RAG comparison
│   │   └── dashboard/page.tsx   # Usage stats per user
│   ├── components/
│   │   ├── ChatMessage.tsx      # Single chat message (user or AI)
│   │   ├── DocumentUpload.tsx   # Drag-and-drop file upload
│   │   ├── SourceCitation.tsx   # Retrieved chunks + relevance scores
│   │   └── AgentReasoning.tsx   # Agent thought/action/observation chain
│   └── lib/
│       └── api.ts               # Typed API client for backend
└── README.md
```

---

## Build Layers

Build in order. Each layer gives you something working.

---

### Layer 1: Basic RAG Backend

**Goal:** A working question-answering API over text documents.

**What to build:**
- FastAPI app with `POST /upload` (accepts .txt, chunks, embeds, stores in ChromaDB)
- `POST /query` endpoint (retrieves relevant chunks, returns LLM answer)
- Use `SentenceSplitter` for chunking (1024 tokens, 200 overlap)
- Use `VectorStoreIndex` with `ChromaVectorStore`
- Use OpenAI for embeddings and LLM via LlamaIndex `Settings`

**LlamaIndex concepts:**
- `Document`, `TextNode` — data primitives
- `SentenceSplitter` — chunking
- `VectorStoreIndex` — standard index type
- `StorageContext` — connects indices to storage backends
- `Settings` — global config (LLM, embed model, chunk size)
- `RetrieverQueryEngine` — retrieval + synthesis pipeline

**Test:** Upload a .txt file via curl, query it, verify you get a grounded answer.

**Files:** `main.py`, `config.py`, `routers/upload.py`, `routers/chat.py`, `rag/indexer.py`

---

### Layer 2: Advanced Retrieval

**Goal:** Understand why retrieval strategy matters. Implement the best ones.

**What to build:**
- `HierarchicalNodeParser` + `AutoMergingRetriever` — chunk at 256/512/1024 tokens, retrieve small chunks, auto-merge into parent when enough children match
- `SentenceWindowNodeParser` + `MetadataReplacementPostProcessor` — retrieve individual sentences, replace with surrounding window for context
- `BM25Retriever` alongside vector search (hybrid retrieval)
- Reranker node postprocessor (Cohere or cross-encoder)
- `QueryFusionRetriever` — generate query variants, fuse results via reciprocal rank fusion
- `/compare` endpoint — same query through basic vs advanced, see quality difference
- Evaluation with `FaithfulnessEvaluator` and `RelevancyEvaluator`

**LlamaIndex concepts:**
- `HierarchicalNodeParser`, `AutoMergingRetriever` — multi-level chunking + merging
- `SentenceWindowNodeParser`, `MetadataReplacementPostProcessor` — sentence-level with context
- `BM25Retriever` — sparse keyword retrieval
- `QueryFusionRetriever` — multi-query fusion
- Node postprocessors (rerankers, filters)
- `FaithfulnessEvaluator`, `RelevancyEvaluator`, `BatchEvalRunner`

**Test:** Run 5 questions through basic and advanced retrieval. Compare answer quality and relevance scores.

**Files:** `rag/retriever.py`, `routers/chat.py` (add /compare)

---

### Layer 3: LlamaParse + Real Documents

**Goal:** Handle real-world PDFs with tables, charts, complex layouts.

**What to build:**
- LlamaParse integration for PDF and DOCX uploads
- `parsing_instruction` support — users describe the document type
- Store parsed Markdown alongside original file
- `GET /documents/{id}/parsed` endpoint to view parsed output
- Route by file type: .pdf/.docx -> LlamaParse, .txt -> simple text loading
- Error handling: parsing failures, malformed files, API rate limits

**LlamaIndex concepts:**
- `LlamaParse` class — the parsing API
- `parsing_instruction` parameter — natural language parsing directives
- `result_type="markdown"` — clean, LLM-friendly output
- Why parsing is the bottleneck in RAG (tables, multi-column, scanned PDFs)

**Test:** Upload a PDF with tables. Verify parsed Markdown preserves table structure. Query table data, get correct answers.

**Files:** `parsing/parser.py`, `routers/upload.py` (update), `routers/documents.py`

---

### Layer 4: Agentic RAG

**Goal:** An agent that reasons about which documents to query and how.

**What to build:**
- Each document gets its own `VectorStoreIndex` wrapped as a `QueryEngineTool`
- Top-level summary index over all documents for routing
- `FunctionCallingAgent` with access to all document tools + summary tool
- Agent decides: which doc(s) to query, whether to decompose, whether to compare
- `SubQuestionQueryEngine` for multi-document questions
- Custom `compare_documents` `FunctionTool` for cross-doc comparison
- `POST /agent-chat` endpoint with `ChatMemoryBuffer` for conversation state

**LlamaIndex concepts:**
- `FunctionCallingAgentWorker` + `AgentRunner` — agent execution
- `QueryEngineTool` — wraps query engine as agent tool
- `FunctionTool` — wraps any Python function as a tool
- `SubQuestionQueryEngine` — query decomposition
- `ChatMemoryBuffer` — multi-turn conversation state
- Tool descriptions — how the agent picks which tool to use
- Simple RAG vs agentic RAG — the key difference

**Test:** Upload 3 different documents. Ask a question requiring info from two of them. Verify the agent queries the right docs and synthesizes a combined answer.

**Files:** `rag/agent.py`, `routers/chat.py` (add /agent-chat)

---

### Layer 5: Workflows

**Goal:** Production-grade event-driven pipelines replacing ad-hoc logic.

**What to build:**

IngestionWorkflow:
- StartEvent -> Parse document -> Chunk -> Validate chunks -> Embed -> Store -> StopEvent
- Validation step: skip chunks that are too short, empty, or garbled
- On failure: log warning, skip bad chunks, continue

QueryWorkflow (corrective RAG pattern):
- StartEvent -> Classify query intent (simple/comparison/multi-doc) -> Route to retriever or agent -> Retrieve -> Evaluate relevance -> If score < threshold: rewrite query and loop back -> Synthesize -> StopEvent

Wire both into existing endpoints. Add workflow step logging.

**LlamaIndex concepts:**
- `Workflow` class — orchestration container
- `@step` decorator — define async steps
- `Event` subclasses — typed messages between steps
- `StartEvent`, `StopEvent` — entry and exit
- `Context` — shared state within a run
- Branching — emit different events based on conditions
- Loops — route back to earlier steps (retry pattern)

**Test:** Upload a document, watch ingestion workflow log each step. Query with a vague question, verify the workflow rewrites it and retries.

**Files:** `rag/workflows.py`, `routers/upload.py` (use IngestionWorkflow), `routers/chat.py` (use QueryWorkflow)

---

### Layer 6: Streaming + Next.js Frontend

**Goal:** Full UI with real-time streaming responses.

**Backend:**
- `StreamingResponse` on chat endpoints via SSE
- Use LlamaIndex `stream_chat()` on query engine / agent
- Stream tokens as `data: {"token": "..."}` events
- Stream source citations after response completes
- Stream agent reasoning steps in real-time

**Frontend pages:**
- `/` — Landing page with drag-and-drop upload, upload progress, recent docs
- `/documents` — Table of documents: file type, upload date, chunk count. Click to view parsed content. Delete button.
- `/chat` — Chat interface. Document selector. Toggle basic/advanced/agent mode. Streaming messages. Source citations. Collapsible agent reasoning panel.
- `/compare` — Same question through basic vs advanced vs agent, side by side with scores

**Components:**
- `ChatMessage.tsx` — message bubble, handles streaming state (typing indicator, partial text)
- `DocumentUpload.tsx` — drag-and-drop zone, file type validation, progress bar
- `SourceCitation.tsx` — expandable card: doc name, chunk text, relevance score
- `AgentReasoning.tsx` — step-by-step thought/action/observation display

**API client (lib/api.ts):**
- Typed functions for every endpoint
- SSE handler that reads stream, calls callback per token
- Error handling for network failures, timeouts

**Note:** Move your current root `page.tsx` chat logic to `app/chat/page.tsx`. The root `page.tsx` should be the upload/landing page.

**Test:** Upload a PDF, go to /chat, ask a question, see the answer stream in word by word with citations.

**Files:** All frontend files + `routers/chat.py` (add streaming)

---

### Layer 7: Multi-User + SaaS Polish

**Goal:** Auth, isolation, and production polish.

**What to build:**
- NextAuth.js on frontend (email/password or GitHub OAuth)
- JWT tokens sent to backend on every request
- Backend auth middleware: validate JWT, extract user ID
- Per-user ChromaDB collections (or metadata filtering) for document isolation
- Per-user SQLite data: documents, query history, token usage
- `/dashboard` page: queries today, total documents, token usage, recent activity
- Rate limiting on API endpoints
- Error handling everywhere: upload failures, LLM timeouts, rate limits, auth failures
- Loading states, error states, empty states in the UI
- Mobile-responsive layout

**Test:** Two accounts, different docs each. User A cannot see user B's documents. Dashboard shows correct per-user stats.

**Files:** `routers/auth.py`, `models/database.py`, all frontend files (add auth), `dashboard/page.tsx`

---

## Setup

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

Create `backend/.env`:
```
OPENAI_API_KEY=your-key-here
LLAMA_CLOUD_API_KEY=your-key-here
```

## Dependencies

### requirements.txt (add per layer)

```
# Layer 1
fastapi
uvicorn[standard]
python-multipart
llama-index-core
llama-index-llms-openai
llama-index-embeddings-openai
llama-index-vector-stores-chroma
chromadb
python-dotenv

# Layer 2
llama-index-retrievers-bm25
sentence-transformers

# Layer 3
llama-parse

# Layer 7
pyjwt
passlib[bcrypt]
```

## Interview Talking Points

After completing this project you can discuss:

1. "I built a full-stack document Q&A platform with Next.js and Python/FastAPI"
2. "I implemented 4 retrieval strategies and can explain why auto-merging + reranking beats naive top-k"
3. "I integrated LlamaParse and understand why document parsing is the hardest problem in RAG"
4. "I built an agentic RAG system where the LLM reasons about which documents to query"
5. "I used LlamaIndex Workflows to build corrective RAG with automatic query rewriting"
6. "I implemented token-by-token streaming from LLM through FastAPI to Next.js via SSE"
7. "I handled multi-tenancy, per-user data isolation, and auth — real SaaS patterns"
8. "I can explain the tradeoff between Agents (autonomous) and Workflows (deterministic, auditable)"
