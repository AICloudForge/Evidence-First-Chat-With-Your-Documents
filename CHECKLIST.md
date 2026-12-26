# Checklist

Details for every step are in [PLAN.md](PLAN.md).
A step is ticked only after you have run it and it has been reviewed.

**Current step: 2.1**

## Phase 0: Project setup

- [x] 0.1 Commit README and plan files, create a branch
- [x] 0.2 Create the `uv` project with `src/` layout
- [x] 0.3 Write `.gitignore`
- [x] 0.4 Groq key in `.env`, `.env.example` added
- [x] 0.5 `config.py` reads settings
- [x] 0.6 First pytest test passes
- [x] **Gate 0** reviewed, questions answered

## Phase 1: Talk to an LLM

- [x] 1.1 Learn the basic terms
- [x] 1.2 Read the Groq limits and confirm the chat model
- [x] 1.3 First Groq call with the `openai` SDK
- [x] 1.4 Print token usage and try the output settings
- [x] 1.5 Handle API errors and rate limits
- [x] 1.6 Save answers given without documents
- [x] **Gate 1** reviewed, questions answered

## Phase 2: Document ingestion and text extraction

- [ ] 2.1 Collect sample documents
- [ ] 2.2 Define the `Document` type
- [ ] 2.3 PDF loader with page numbers
- [ ] 2.4 DOCX and Markdown/TXT loaders
- [ ] 2.5 Choose loader by type, handle bad files
- [ ] 2.6 Inspect the extracted text
- [ ] 2.7 Write the first 10 evaluation questions
- [ ] **Gate 2** reviewed, questions answered

## Phase 3: Chunking

- [ ] 3.1 Write your own splitter, with tests
- [ ] 3.2 Find bad cuts
- [ ] 3.3 Use LangChain's recursive splitter
- [ ] 3.4 Keep metadata and add stable chunk IDs
- [ ] 3.5 Compare three chunk sizes
- [ ] **Gate 3** reviewed, questions answered

## Phase 4: Embeddings and semantic search by hand

- [ ] 4.1 Embed three sentences locally
- [ ] 4.2 Write cosine similarity
- [ ] 4.3 Embed all chunks in batches and save the vectors
- [ ] 4.4 Write `search(question, k)`
- [ ] 4.5 Test paraphrases and exact terms
- [ ] **Gate 4** reviewed, questions answered

## Phase 5: Vector database

- [ ] 5.1 Store chunks in ChromaDB on disk
- [ ] 5.2 Compare with the NumPy search
- [ ] 5.3 Filter by document
- [ ] 5.4 Repeatable ingestion: no duplicates or stale chunks
- [ ] 5.5 One command to ingest `data/`
- [ ] 5.6 Try FAISS and note the differences
- [ ] **Gate 5** reviewed, questions answered

## Phase 6: Evidence-first RAG

- [ ] 6.1 Build the prompt with numbered chunks
- [ ] 6.2 Add grounding and citation rules
- [ ] 6.3 Return structured output
- [ ] 6.4 Check citations in code
- [ ] 6.5 Refuse when evidence is missing
- [ ] 6.6 Test prompt injection from a document
- [ ] 6.7 Rebuild the flow with LangChain
- [ ] 6.8 Compare with the Phase 1 answers
- [ ] **Gate 6** reviewed, questions answered

## Phase 7: FastAPI backend

- [ ] 7.1 App with `/health`
- [ ] 7.2 `POST /ask`
- [ ] 7.3 `POST /documents` with safe upload checks
- [ ] 7.4 List and delete documents
- [ ] 7.5 Clear errors and safe logging
- [ ] 7.6 API tests with a fake LLM
- [ ] **Gate 7** reviewed, questions answered

## Phase 8: Evaluation

- [ ] 8.1 Grow to about 25 questions
- [ ] 8.2 Measure retrieval hit rate
- [ ] 8.3 Measure citations and refusals
- [ ] 8.4 Label failures and save the baseline
- [ ] **Gate 8** reviewed, questions answered

## Phase 9: Improve it

- [ ] 9.1 Tune chunk size and k
- [ ] 9.2 Add keyword search and combine
- [ ] 9.3 Try reranking
- [ ] 9.4 Support follow-up questions
- [ ] **Gate 9** reviewed, questions answered

## Phase 10: UI and finishing

- [ ] 10.1 Streamlit chat page
- [ ] 10.2 Show sources with quotes
- [ ] 10.3 Show progress while the answer is prepared
- [ ] 10.4 Dockerfile
- [ ] 10.5 Rewrite the README
- [ ] **Final gate** demo done

## Review log

| Date | Step | Result | Notes to remember |
| --- | --- | --- | --- |
| 2026-12-25 | 0.1-0.3, 0.5, 0.6 | Done by tutor, 6 tests pass | 0.4 is waiting for the real key |
| 2026-12-25 | 0.4, Gate 0 | Passed | Git history keeps leaked keys; `uv.lock` pins exact versions |
| 2026-12-26 | 1.1-1.3 | Passed | System message = how to answer; user message = the question |
| 2026-12-26 | 1.4 | Passed | Thinking uses output tokens too; `finish: length` = cut off |
| 2026-12-26 | 1.5 | Passed | Retry only failures that can fix themselves, and stop after a few tries |
| 2026-12-26 | 1.6, Gate 1 | Passed | A confident answer can be a hallucination; check it against the source document |
