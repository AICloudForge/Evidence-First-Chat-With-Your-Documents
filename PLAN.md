# Learning Plan: Evidence-First Chat With Your Documents

The goal is to learn RAG (Retrieval-Augmented Generation) by building it by hand.
Track progress in [CHECKLIST.md](CHECKLIST.md). This file explains each step.

## What we are building

A chatbot that answers only from your uploaded documents, shows where each answer came from,
and says "I don't know" when the documents do not contain the answer.

```text
INGEST (once per document)
  file -> extract text -> split into chunks -> embed -> store in vector DB

ASK (every question)
  question -> embed -> find similar chunks -> prompt with chunks -> LLM
           -> check citations -> answer + sources
```

## How we work

1. **Tutor explains** one step: the idea, why it matters, and what to build.
2. **Tutor gives the code for that step**, with an explanation. You add it to the project yourself.
   (Phase 0 was set up by the tutor.)
3. **You run it** and say "review 2.3" (the step number), pasting any output or error.
4. **Tutor reviews** your change: what is right, what must be fixed, what could be better.
5. **You fix and commit.** Then the tutor ticks the step and gives the next one.

At the end of each phase there is a **review gate**: a review of the whole phase and a few questions
for you to answer in your own words. The next phase starts after the gate passes.

Useful phrases: `next step`, `explain again`, `let me try first`, `review 2.3`.

## Technology choices

| Need | Choice | Why |
| --- | --- | --- |
| Language and packages | Python 3.12, `uv` | Both already installed |
| LLM provider | Groq, at `https://api.groq.com/openai/v1` | You have a key, and it works with the `openai` SDK |
| Chat model | `openai/gpt-oss-120b` | Strongest fit of the three for grounded answers |
| Spare chat model | `openai/gpt-oss-20b` | For quick experiments; change it in config only |
| Embedding model | `BAAI/bge-small-en-v1.5`, run locally with `fastembed` | Groq's model list has no embedding model; this one is free and needs no key |
| Structured output | Groq strict JSON schema | Supported by both gpt-oss models |
| RAG framework | LangChain 1.x | Used after you have built the idea by hand |
| Vector database | ChromaDB, with a short FAISS comparison | Chroma stores text and metadata and saves to disk |
| API | FastAPI | Named in the README |
| Tests | pytest | Standard choice |

**Watch out for old tutorials.** Many LangChain examples online were written for 0.x versions and
use imports that have since moved. Prefer the official 1.x docs.

`qwen/qwen3.8-27b` is not used: Groq marks it as a preview model that may be removed at short notice,
and this project does not need image input.

## Working within the Groq limits

Limits for each model: 10 requests per minute, 100 requests per day, 8,000 tokens per minute,
200,000 tokens per day.

A typical question with 5 chunks may use about 3,000 tokens (an estimate; you measure it in Phase 6).
At that size the token limits are reached first:

| Activity | What fits |
| --- | --- |
| Asking questions | About 2 per minute, about 65 per day |
| One full 25-question answer evaluation | About 75,000 tokens, 10 minutes or more |
| Embedding, search and retrieval evaluation | No Groq limit, because they run on your PC |

So we keep prompts small, save answers to avoid paying for the same call twice, and test retrieval
without the LLM. This is enough for learning and a demo, but not for many users at once.

## Target folder structure

It grows phase by phase. Do not create it all on day one.

```text
src/evidence_chat/
  config.py       settings from .env            (Phase 0)
  llm.py          chat model calls              (Phase 1)
  loaders.py      PDF / DOCX / MD -> text       (Phase 2)
  chunking.py     text -> chunks                (Phase 3)
  embeddings.py   text -> vectors               (Phase 4)
  store.py        vector database               (Phase 5)
  rag.py          retrieve + prompt + cite      (Phase 6)
  api.py          FastAPI app                   (Phase 7)
tests/
eval/questions.jsonl                            (started in Phase 2)
data/             your documents, not committed
```

---

## Phase 0: Project setup

**Learn:** a clean Python project and safe handling of secrets.

| Step | What you do | Done when |
| --- | --- | --- |
| 0.1 | Commit the README change and these plan files, then create a branch for this phase | `git status` is clean |
| 0.2 | Create the project with `uv` using a `src/` layout | `uv run python -c "import evidence_chat"` works |
| 0.3 | Write `.gitignore`: `.env`, `.venv/`, `data/`, `chroma_db/`, caches | `git status` does not list those paths |
| 0.4 | Put your Groq key in `.env` as `GROQ_API_KEY`, add `.env.example` with no real key | `git check-ignore .env` prints `.env` |
| 0.5 | Write `config.py` with `pydantic-settings`: key, base URL, chat model, embedding model | A missing key gives a clear error; the key is never printed |
| 0.6 | Add pytest and one test for config | `uv run pytest` passes |

**Note:** never paste the key into chat, code or a screenshot. It belongs only in `.env`.

**Gate questions:** Why must a leaked key be revoked and not just deleted from the file? What does a lock file give you?

## Phase 1: Talk to an LLM

**Learn:** LLM integration, and why an LLM alone is not enough.

| Step | What you do | Done when |
| --- | --- | --- |
| 1.1 | Learn the terms: token, context window, system and user message, temperature | You can explain each in one sentence |
| 1.2 | Read the Groq model page and limits; confirm the chat model in config | You can say why we use 120b and what limits it has |
| 1.3 | Call Groq with the plain `openai` SDK by changing its base URL, no LangChain | A question returns an answer |
| 1.4 | Print token usage; try `reasoning_effort` and `max_completion_tokens` | Usage shows for every call; you have seen what a too-low output limit does |
| 1.5 | Handle a wrong key, a timeout and a rate limit (status 429, wait for `retry-after`) | Each gives a readable message; retries stop after a few attempts |
| 1.6 | Ask "How does CAP handle authorization?" and one question about a private or invented fact | You have saved both answers and noted what cannot be verified |

**Gate questions:** Why can a model sound certain and be wrong? Where would you look to verify the 1.6 answer?

## Phase 2: Document ingestion and text extraction

**Learn:** answer quality is limited by the text you extract.

| Step | What you do | Done when |
| --- | --- | --- |
| 2.1 | Put 2-3 documents in `data/`, for example SAP CAP pages saved as PDF | At least one PDF and one other format |
| 2.2 | Define a `Document` type: text plus metadata (source, page) | Used by every loader |
| 2.3 | Write a PDF loader with `pypdf`, one `Document` per page | Page numbers match the real PDF |
| 2.4 | Write DOCX and Markdown/TXT loaders | All formats return the same type |
| 2.5 | Choose the loader by file type; handle unsupported, empty and scanned files | Each case gives a clear message |
| 2.6 | Read the extracted text and note problems: headers, broken lines, tables | A short list of real problems |
| 2.7 | Write 10 questions in `eval/questions.jsonl` with expected source and page; include 3 the documents cannot answer | File is committed |

**Gate questions:** Why store the page number now and not later? Why does a scanned PDF return no text?

## Phase 3: Chunking

**Learn:** how to cut text so that each piece is findable and still makes sense.

| Step | What you do | Done when |
| --- | --- | --- |
| 3.1 | Write a simple fixed-size splitter with overlap yourself | Tests cover short text, exact size and overlap |
| 3.2 | Read 10 chunks and find bad cuts | You can show one example |
| 3.3 | Use LangChain's `RecursiveCharacterTextSplitter` | You can explain how its output differs from 3.1 |
| 3.4 | Keep source and page on each chunk and add a stable chunk ID | Same file in, same IDs out |
| 3.5 | Compare three chunk sizes, all under the embedding model's 512-token input limit | A small table of chunk count and average length |

**Gate questions:** What goes wrong when chunks are too small? Too large? What is overlap for?

## Phase 4: Embeddings and semantic search by hand

**Learn:** what a vector database does, by building a tiny one first.

| Step | What you do | Done when |
| --- | --- | --- |
| 4.1 | Embed three sentences locally with `fastembed`, two with similar meaning | You see vectors of length 384, with no API call |
| 4.2 | Write cosine similarity with NumPy | The similar pair scores highest |
| 4.3 | Embed all chunks in batches and save the vectors | Chunk count and time are printed; a second run loads the saved vectors |
| 4.4 | Write `search(question, k)` over a NumPy array | Returns top chunks with score, source and page |
| 4.5 | Try your Phase 2 questions, with paraphrases and exact terms such as `@restrict` | You have noted where search works and fails |

**Gate questions:** Why must questions and chunks use the same embedding model? Does a high score mean the chunk answers the question?

## Phase 5: Vector database

**Learn:** persistence, metadata filters and re-ingestion.

| Step | What you do | Done when |
| --- | --- | --- |
| 5.1 | Write a small LangChain adapter for your embedding function, then store chunks in ChromaDB through `langchain-chroma`, saved to disk | Data survives a restart |
| 5.2 | Repeat the 4.5 searches | Results are close to your NumPy version, or you can explain why not |
| 5.3 | Filter by source document | Only that document's chunks return |
| 5.4 | Make ingestion repeatable: ingest twice, change a file, delete a file | No duplicates and no stale chunks |
| 5.5 | Write one command that ingests the whole `data/` folder | One command, with a summary at the end |
| 5.6 | Build the same small index in FAISS | A short note on when you would choose each |

**Gate questions:** What does Chroma do that FAISS leaves to you? What must happen if you change the embedding model?

## Phase 6: Evidence-first RAG (the core of the project)

**Learn:** context retrieval, prompt engineering, citations and grounded answers.

| Step | What you do | Done when |
| --- | --- | --- |
| 6.1 | Build a prompt with numbered chunks and the question | You can print the exact prompt and its real token count, and compare it with the 3,000 estimate |
| 6.2 | Write the rules: use only the evidence, cite `[1]`, say when evidence is missing | Answers contain citations |
| 6.3 | Return structured output with Groq's strict JSON schema: answer, citations with exact quotes, and an `answerable` flag | Output is a validated object, not free text |
| 6.4 | **Check citations in code**: the cited chunk was retrieved and the quote is really in it | A fake citation is caught by a test |
| 6.5 | Refuse when evidence is missing | The 3 unanswerable questions are refused |
| 6.6 | Treat document text as data: add a file saying "ignore your instructions" and test it | The bot does not obey it, and you know this defence is not perfect |
| 6.7 | Rebuild the flow with LangChain and `langchain-groq` | Same behaviour; you can say what LangChain saved you |
| 6.8 | Compare with the answers saved in 1.6 | You can show the difference |

**Gate questions:** Does a real quote prove that the answer is right? What is the difference between a retrieval failure and a generation failure?

## Phase 7: FastAPI backend

**Learn:** turning a script into a service.

| Step | What you do | Done when |
| --- | --- | --- |
| 7.1 | Create the app with `GET /health` | `/docs` opens in the browser |
| 7.2 | Add `POST /ask` with request and response models | Returns answer and sources |
| 7.3 | Add `POST /documents` with checks on type, size and file name | Bad uploads are rejected; a name like `../../x` cannot escape the folder |
| 7.4 | Add list and delete endpoints for documents | A deleted document no longer appears in answers |
| 7.5 | Return clear errors and log without secrets | No stack traces reach the client |
| 7.6 | Write API tests with the LLM replaced by a fake | Tests run with no network and no cost |

**Gate questions:** Why fake the LLM in tests? What would you add before exposing this to the internet?

## Phase 8: Evaluation

**Learn:** to measure quality instead of guessing.

| Step | What you do | Done when |
| --- | --- | --- |
| 8.1 | Grow the question set to about 25 | Mix of easy, paraphrased, exact-term and unanswerable |
| 8.2 | Measure retrieval: is the expected page in the top k? | One command prints hit rate |
| 8.3 | Measure answers: valid citations, correct refusals. Pace the calls and save each answer | Scores are saved to a file; an interrupted run continues where it stopped |
| 8.4 | Read every failure and label it: extraction, chunking, retrieval or generation | A baseline table with causes |

**Gate questions:** Why measure retrieval separately from answers? How much can you trust 25 questions?

## Phase 9: Improve it

**Learn:** to change one thing at a time and keep only what the numbers support.

| Step | What you do | Done when |
| --- | --- | --- |
| 9.1 | Tune chunk size and k | Before and after scores recorded |
| 9.2 | Add keyword search (BM25) and combine it with vector search | Exact-term questions are measured again |
| 9.3 | Try reranking the retrieved chunks with a local model | Kept or dropped based on scores and speed |
| 9.4 | Support follow-up questions by rewriting them with chat history | "And how do I test it?" works after a first question |

**Gate questions:** Which change helped most, and how do you know? Which one was not worth it?

## Phase 10: UI and finishing

**Learn:** presenting evidence to a user and packaging the project.

| Step | What you do | Done when |
| --- | --- | --- |
| 10.1 | Build a simple Streamlit chat page that calls your API | You can upload a file and ask |
| 10.2 | Show each source: file, page and quoted text | A reader can check an answer without opening code |
| 10.3 | Show progress ("searching", "writing", "checking citations"). Groq cannot stream structured output, so we do not stream the answer | The user is never looking at a frozen page |
| 10.4 | Add a Dockerfile | Runs in a container; the key is passed in, not built in |
| 10.5 | Rewrite the README: setup, architecture, scores, limits | Someone new can run it from the README alone |

**Final gate:** a demo with one good answer, one refusal, and one known failure you can explain.

---

## README topics and where you learn them

| Topic | Phase |
| --- | --- |
| LLM integration | 1 |
| Document ingestion, text extraction | 2 |
| Chunking and embeddings | 3, 4 |
| Semantic search | 4 |
| Vector databases | 5 |
| Context retrieval, RAG architecture | 6 |
| Prompt engineering | 6 |
| Source citations and grounded responses | 6, 8 |

## Ground rules

- Do not commit API keys, company documents or anything confidential. Embedding happens on your PC, but each
  question and its retrieved chunks are sent to Groq, so use public documents while learning.
- Make small commits, one per step, for example `phase-2.3: add pdf loader`.
- If a step is unclear or too large, say so and we split it.
