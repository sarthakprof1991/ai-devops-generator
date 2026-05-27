# AI DevOps Generator

> Turn a one-line requirement into a complete Azure DevOps user story — grounded in your actual codebase.

[![.NET](https://img.shields.io/badge/.NET-8.0-512BD4?style=flat&logo=dotnet)](https://dotnet.microsoft.com/)
[![Angular](https://img.shields.io/badge/Angular-21-DD0031?style=flat&logo=angular)](https://angular.io/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--5.x-412991?style=flat&logo=openai)](https://openai.com/)
[![Azure](https://img.shields.io/badge/Azure-App%20Service-0078D4?style=flat&logo=microsoftazure)](https://azure.microsoft.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A production AI agent that bridges the gap between **plain-English requirements** and **engineering-ready Azure DevOps work items** — by reading your real codebase, generating grounded user stories, posting them to DevOps, and learning from feedback over time.

This repository contains a **simplified, public demo** of the architecture. The full production system serves an enterprise commercial real estate platform and is deployed on Azure.

---

## Table of Contents

- [The Problem](#the-problem)
- [What This Tool Does](#what-this-tool-does)
- [End-to-End Flow](#end-to-end-flow)
- [Key Capabilities](#key-capabilities)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [The "Brain" — Context Retrieval (RAG)](#the-brain--context-retrieval-rag)
- [The "Memory" — Learning Loop](#the-memory--learning-loop)
- [QA Test Cases — Generated and Posted](#qa-test-cases--generated-and-posted)
- [What's In This Demo vs The Full Version](#whats-in-this-demo-vs-the-full-version)
- [Running the Demo](#running-the-demo)
- [About the Author](#about-the-author)

---

## The Problem

> *"AI is going to take my job."*

There's a fear in the industry right now that AI will replace engineers. I've spent the last several months proving the opposite: **AI is a brilliant teammate that needs your context to be useful**.

Here's the story I tell to make this concrete:

Imagine a new engineer, Manoj, who moves to a new city. He sits next to Akash — the brilliant know-everything colleague who has read every book and visited every neighborhood. Manoj asks Akash where to rent. Akash says *"Banjara Hills."* It's beautiful — and four times Manoj's budget. *"Try Kukatpally — cheaper."* It's affordable, but the area feels unsafe. *"Try Kondapur — safe, affordable, well-built."* Manoj finds his home.

Akash was brilliant the whole time. Every answer was a real, valid option. But he was **answering the question Manoj asked, not the question Manoj meant**. Manoj only found his home because — round by round — he learned to tell Akash what mattered: budget, safety, build quality.

**Replace Akash with ChatGPT. The story is the same.**

A Product Owner writes *"add bulk approval to invoices"* — that's a one-line input with no context. Generic AI tools produce generic stories with imaginary file paths and vague acceptance criteria. The output is impressive at first glance and useless on second read.

This tool fixes that by giving the AI the missing context: **your actual codebase**.

---

## What This Tool Does

A user types a one-line requirement. Within seconds, the tool:

1. **Reads relevant slices of the user's actual codebase** via vector search across indexed repositories.
2. **Detects the architecture stack** (ASP.NET MVC, React SPA, Python microservice, etc.) — including polyglot repos with multiple stacks.
3. **Generates a complete user story** with:
   - Story title + As/I want/So that description
   - 6+ acceptance criteria in GIVEN / WHEN / THEN format
   - 6+ engineering tasks with file-path-level specificity
   - Per-task confidence scores ("high" / "medium" / "low") with reasoning
   - Hallucination guard: file paths not in retrieved context are auto-flagged
4. **Streams the output as it's generated** — the user sees the story take shape in real time.
5. **Lets the user refine via natural language** — *"make task 3 more specific"* — without re-generating from scratch.
6. **Posts to Azure DevOps with one click** — story + child tasks + custom fields, all linked correctly.
7. **(Optionally) generates QA test cases** — structured Test Case work items with action/expected steps, linked to the story via "Tests".
8. **Collects feedback** (Good / Edit / Wrong) at creation time AND after implementation.
9. **Mines feedback into a memory pool** — past good stories from the team become exemplars that the AI sees on every future generation, so the tool gets better at writing for *your* team over time.

---

## End-to-End Flow

![End-to-end flow](docs/flowchart.png)

The eight-stage pipeline, end to end:

| # | Stage | What happens |
|---|---|---|
| 1 | **User Input** | Plain-English requirement + selection of indexed repos |
| 2 | **Context Retrieval** | Vector search across repo embeddings + architecture-aware query expansion |
| 3 | **AI Generation** | GPT-5.x with the grounded prompt produces the story + tasks |
| 4 | **Preview & Refine** | User reviews the streamed output, refines via natural language |
| 5 | **Create in DevOps** | Story + child tasks pushed with full hierarchy + custom fields |
| 6 | **Feedback Captured** | At-creation and post-implementation ratings |
| 7 | **Background Miner** | Every 6 hours: joins feedback to generations, builds exemplars |
| 8 | **Exemplar Memory** | Per-org pool of past good stories — fed back into Step 3 |

That last loop — from Step 8 back to Step 3 — is what makes the tool **learn over time**.

---

## Key Capabilities

### 🎯 Grounded story generation
Every generated story references **real file paths** from the team's actual codebase. Stories cite `/services/InvoiceService.cs` and `/views/Invoice/Edit.cshtml` because those files are loaded into the prompt via vector search before generation — not because the AI guessed.

### 🌐 Multi-technology aware
The tool understands polyglot repositories. A repo with both ASP.NET Core backend and React frontend produces stories that touch both stacks correctly. A repo with Python microservices and SSRS reports produces stories that respect both stacks. The architecture is detected from the repo content, not guessed from the requirement.

### 🔗 Multi-repository context
Connect multiple repositories across projects. The retriever pulls relevant code from all of them, ranked by relevance. A story spanning a backend repo and a separate UI repo gets context from both — exactly the cross-cutting view a senior engineer would assemble manually.

### ✏️ Natural-language refinement
Don't like the third task? Don't regenerate. Type *"make task 3 reference the existing audit logger pattern."* The AI refines just what you asked while preserving everything else. SSE streams the refined version live.

### 🎚️ Per-task confidence scoring
Every task carries a confidence indicator (`high` / `medium` / `low`) and a one-sentence justification. *"medium — also consider /Services/PaymentService.cs; both could match."* The PO can hand the high-confidence work to a developer without further verification, and route the low-confidence ones to engineering scoping.

### 🛡️ Hallucination safety net
After generation, a post-processing pass scans every cited file path against the whitelist of paths actually shown to the AI. Paths the AI invented (rather than copied from context) get flagged with `⚠ AI cited file path(s) NOT present in retrieved context`. The PO sees the warning before clicking Create.

### 🧪 QA test cases — generated and linked
With one click, the AI also produces structured QA test cases for the story. Each becomes an Azure DevOps Test Case work item with proper action/expected steps and a "Tests" link back to the User Story. Discoverable in Azure DevOps Test Plans, runnable by QA, exportable to automation tools.

### 🧠 Learning over time
Good ratings get mined into a per-organisation exemplar pool. On every new request, the most similar past good stories are injected into the prompt as few-shot examples. The model picks up the team's preferred style, granularity, and AC depth without any prompt-engineering effort from the developer. The tool gets measurably better at writing for *your* team the more it's used.

### 🔐 Enterprise-grade security
- **Microsoft Entra ID SSO** — no passwords, no PATs.
- **Token forwarding** — the user's Entra access token is used to call Azure DevOps; no service-account credentials stored.
- **Azure Key Vault** for OpenAI API keys and blob storage secrets.
- **Per-user audit trail** of every generation, feedback, and DevOps write.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  Angular SPA  ◄──── Entra ID SSO (MSAL.js)                      │
│                                                                  │
│  Generate page  │  Review page  │  Test Cases page  │  Settings │
└───────────────────────────┬─────────────────────────────────────┘
                            │  HTTPS + JWT Bearer
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  .NET 8 API (Azure App Service)                                 │
│                                                                  │
│  Controllers:   WorkItems · Feedback · Generations · Memory     │
│  Services:      AI · AzureDevOps · RepoContextRetriever ·       │
│                 EmbeddingService · SummarizationService ·       │
│                 ExemplarStore                                   │
└─────────┬───────────────────────┬───────────────────────┬───────┘
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────────┐   ┌──────────────────┐
│  OpenAI API     │    │  Azure DevOps API   │   │  Azure Blob      │
│  (GPT-5.x +     │    │  (work items,       │   │  Storage         │
│   embeddings)   │    │   iterations,       │   │  (vectors,       │
│                 │    │   repo content)     │   │   summaries,     │
│                 │    │                     │   │   exemplars,     │
│                 │    │                     │   │   feedback log)  │
└─────────────────┘    └─────────────────────┘   └──────────────────┘
```

---

## Technology Stack

**Backend**
- **.NET 8** Web API on **Azure App Service**
- **OpenAI .NET SDK** — chat completions + embeddings (text-embedding-3-small)
- **Microsoft.Identity.Web** — Entra ID JWT validation
- **RestSharp** — Azure DevOps REST integration
- **Polly** — retry policies + circuit breaker
- **Azure.Storage.Blobs** — vector index + feedback persistence
- **ML.NET tokenizer** (TiktokenTokenizer) — token-accurate chunking

**Frontend**
- **Angular 21** (standalone components) on **Azure Static Web Apps**
- **MSAL.js / @azure/msal-angular** — Entra ID PKCE flow
- **Server-Sent Events** (native fetch) — streaming generation
- **RxJS** — reactive state

**Infrastructure**
- **Azure App Service** (API) + **Azure Static Web App** (UI)
- **Azure Blob Storage** — vector indexes, summaries, exemplars, feedback JSONL
- **Azure Key Vault** — secrets (OpenAI keys, blob connection strings, client secrets)
- **Azure Entra ID** — SSO, OAuth, token-based access control to Azure DevOps

**AI / ML**
- **GPT-5.5** for repo summarization (the "brain") — written once, reused thousands of times
- **GPT-4o** for story / AC / task / test-case generation (the "voice") — tuned for natural prose
- **text-embedding-3-small** for vector similarity search
- Per-pipeline model selection — different models for different jobs, configured via App Service settings

---

## The "Brain" — Context Retrieval (RAG)

This is the engine that prevents the AI from making things up.

### How it works

```
                              ┌─────────────────────────┐
   1. User types requirement  │                         │
                              ▼                         │
   2. Embed requirement →   text-embedding-3-small      │
                              │                         │
   3. Vector search ────────┐ │                         │
                            ▼ ▼                         │
                  ┌──────────────────────┐              │
                  │ Per-repo vector      │              │
                  │ index (Azure Blob)   │              │
                  │ - File-level chunks  │              │
                  │ - File summaries     │              │
                  │ - Repo map           │              │
                  └──────────┬───────────┘              │
                             │                          │
   4. Top-K relevant chunks  │                          │
                             ▼                          │
   5. Architecture detection (asp_net_core,             │
      python_microservice, react_spa, ssrs, etc.)      │
                             │                          │
   6. Query expansion adds stack-specific terms         │
                             │                          │
   7. Multi-repo merge + ranking                        │
                             │                          │
   8. Compose context bundle ──────────────────────────┘
                             │
                             ▼
                  Inject into the system prompt
```

### What gets indexed

Every connected repository goes through a one-time **indexing pipeline**:

1. **Chunking** — Source files are split into token-bounded chunks (using OpenAI's tiktoken `cl100k_base` so chunk boundaries respect the same tokenizer the LLM uses). Each chunk has its file path, start line, and end line preserved.
2. **Embedding** — Each chunk is converted to a 1536-dim vector via OpenAI's `text-embedding-3-small`. Batched 96 inputs per API call to amortize overhead.
3. **Summarization** — Each file is summarized by GPT-5.5 (one paragraph, captures purpose + architecture role). The whole repo also gets a 300-500 word repo-level summary plus an architecture-type tag.
4. **Persistence** — The full index (chunks + embeddings + summaries) is stored as gzipped binary blobs in Azure Storage. Loading a repo into memory takes ~1-5 seconds.
5. **Incremental updates** — When commits land, only changed files are re-chunked + re-embedded + re-summarized. The vector store supports partial updates.

### Architecture-aware retrieval

Different stacks have different file conventions. A Python project's controller equivalent is `views.py`; a React project's is `components/`; a Rails project's is `app/controllers/`. The retriever uses the detected architecture to expand the search query with stack-appropriate terms — so a search for "invoice approval" in a Python project also matches `views.py`, `models.py`, `serializers.py`, while the same search in a React project matches `components/`, `hooks/`, `store/`.

This is why a polyglot repo with both an ASP.NET backend and a React frontend produces stories that touch both correctly.

---

## The "Memory" — Learning Loop

The tool gets better at writing for *your* team over time. Here's how.

### What gets remembered

Every time a user rates a generated task as **good** (either at creation time on the Preview page, or post-implementation on the Review page), that rating gets logged to Azure Blob with the full context:

- The original user requirement
- The full generated story / tasks / ACs
- Which repos were used as context
- A server-minted `generationId` linking the rating to the exact generation that produced it

### Mining

A background job runs every 6 hours. It:

1. Sweeps the feedback corpus for "good" ratings from the last 60 days
2. Joins each rating to its corresponding generation record (via `generationId`)
3. Embeds the original requirement using the same `text-embedding-3-small` model used for code
4. Writes the result to a per-organisation **exemplar pool** stored in Azure Blob

### Injection

On every new generation request:

1. Embed the new requirement
2. Search the exemplar pool for top-3 most-similar past good stories
3. Apply recency decay (a 90-day-old exemplar contributes ~50% as much to ranking as one from today)
4. Filter to similarity ≥ 0.65 (no off-topic exemplars)
5. Inject the matched exemplars into the system prompt as few-shot examples

### Cold-start safety

The injection only activates once an org has ≥10 mined exemplars. Below that threshold, the system gracefully degrades to base-prompt behavior — no risk of one user's idiosyncratic phrasing dominating output during the early weeks of adoption.

### Why this beats hand-tuning prompts

Prompt engineering doesn't scale. Every team writes stories slightly differently — some want detailed tasks, some want terse ones; some emphasise UI behavior, others focus on data integrity. A single hand-tuned prompt can't make everyone happy. **A self-tuning memory does.** Each org converges on its own preferred output shape through feedback alone, without anyone changing the prompt.

---

## QA Test Cases — Generated and Posted

A toggle in Settings activates QA test case generation alongside every story.

### What gets generated

For each story, the AI produces **6–12 manual QA test cases**, each with:

- **Title** — a complete scenario name (e.g. *"Display 403 page when read-only user attempts to delete a schedule"*)
- **Description** — structured with `Precondition:`, `Test Data:`, and `Scope:` sections
- **3–8 steps**, each with an `Action` (what the tester does) and an `Expected` result (observable outcome)

### Categories covered

Every test case set covers (at minimum) these six mandatory categories:

1. **Primary happy path** — the main workflow succeeds
2. **Alternate happy path** — a secondary valid input also succeeds
3. **Invalid input** — bad/empty/malformed data
4. **Backend / service failure** — API timeout, 500, DB unavailable
5. **Edge / boundary** — empty list, single item, max items, special chars
6. **UI behavior** — loading state, disabled controls, optimistic updates, toasts

When the story warrants, additional cases cover persistence, concurrency, authorization, regression, audit logging, and data integrity.

### Posted to Azure DevOps as proper Test Case work items

Each test case becomes an Azure DevOps **Test Case work item** with:

- Structured `Microsoft.VSTS.TCM.Steps` field — so QA can run the test directly from Test Plans
- **"Tests" link back to the User Story** — discoverable in the story's relationships rollup
- Default state (Design) so QA can move it to Ready when they're ready to execute
- Unassigned by default — QA picks them up

### Automation-friendly

Test case descriptions use **conditional data references** (*"any Transaction with at least 3 payment schedules"*) instead of fabricated production-looking IDs. URLs use `{placeholder}` syntax. This makes the tests directly consumable by AI-driven browser automation tools (Vercel, Reflect.run, Mabl, etc.) without modification.

---

## What's In This Demo vs The Full Version

This public repository is a **deliberately simplified** showcase of the architecture and approach. It includes:

✅ **Working .NET 8 API skeleton** with the same Controller/Service/Model structure as the full version  
✅ **Simple single-page UI** demonstrating the streaming generation flow  
✅ **Real OpenAI integration** — bring your own API key and see live generation  
✅ **Architecture documentation** matching the production system

It deliberately **does not** include:

❌ Repository indexing / vector search (the "Brain")  
❌ Memory / exemplar mining (the "Learning Loop")  
❌ QA test case generation pipeline  
❌ Azure DevOps integration  
❌ Entra ID SSO / multi-tenant auth  
❌ Multi-org / multi-project / multi-repo orchestration  
❌ Feedback collection / Review page  
❌ Test Cases page  
❌ Hallucination post-processor  
❌ Production observability + cost dashboards

The full system is a multi-tenant production deployment serving a real engineering organization. This demo is for sharing the architecture and the ideas.

---

## Running the Demo

### Prerequisites

- .NET 8 SDK ([download](https://dotnet.microsoft.com/download/dotnet/8.0))
- An OpenAI API key ([get one](https://platform.openai.com/api-keys))
- Any modern browser

### 1. Configure your OpenAI key

```bash
cd api
cp appsettings.example.json appsettings.Development.json
# Edit appsettings.Development.json and paste your OpenAI key
```

Or set it via environment variable:

```bash
export OpenAI__ApiKey=sk-...your-key-here...
```

### 2. Run the API

```bash
cd api
dotnet run
# API listens on http://localhost:5000
```

### 3. Open the UI

```bash
# In a new terminal:
cd ui
# Just open index.html in your browser, OR serve it:
python -m http.server 8080
# Then visit http://localhost:8080
```

### 4. Generate a story

Type a requirement like *"Add a CSV export to the invoice list page"* and click **Generate**. Watch the story stream in token-by-token.

---

## About the Author

I'm a Software Architect specializing in AI-augmented developer tooling. The full production version of this tool is deployed inside an enterprise platform where it has measurably accelerated story authoring (~25× faster) and standardized output quality across teams.

This project was built in evenings as an exploration of:
- How RAG can be applied to make LLMs reliable in enterprise developer-tool contexts
- How self-tuning feedback loops can replace endless prompt engineering
- How the right architecture lets an LLM act as a **partner** to engineers, not a replacement

The full version is currently in production. This public repo exists to share the architecture and ideas with the wider community.

**Connect**: [LinkedIn](https://www.linkedin.com/in/your-handle) · [GitHub](https://github.com/your-handle)

---

## License

[MIT](LICENSE) — free to use, fork, learn from, build on top of.
