# Blueprint AI — Plan

## Top-Level Overview

**Goal:** Build a custom **Blueprint AI** Bob IDE mode that acts as an AI Architecture Co-Pilot
for the **Repository → Architecture** use case. A developer or architect opens a repository in
Bob, switches to the Blueprint AI mode, and the agent:

1. Scans the codebase to understand the implemented architecture.
2. Detects or reads an existing architecture diagram if present in the repo.
3. Reviews the architecture against a six-pillar well-architected checklist.
4. Keeps the user in the loop — presents findings one pillar at a time with scoring.
5. Generates an updated Mermaid architecture diagram reflecting the current and/or proposed state.
6. Produces business-friendly and technical documentation, writing it to the repo on confirmation.

**What Blueprint AI is NOT:** A diagram generator. It is an agent that thinks like a senior
architect — understand first, review second, improve third, visualize fourth, document fifth.

**Tagline:**
> Existing AI: Code → Diagram
> Blueprint AI: Code → Understand → Review → Improve → Diagram → Documentation

---

## MVP Scope (Hackathon — 5 Days)

- Use Case: **Repository → Architecture** only (business idea flow is future work).
- Input: Open repository as active Bob workspace.
- Architecture diagram input: file path in repo (PNG/drawio/md) OR inferred from code if absent.
- Output: six-pillar review with scores, Mermaid diagram rendered in chat, markdown docs in repo.
- All AI reasoning happens inside Bob. MCP server handles only: Mermaid formatting, Draw.io
  export, and writing files to the workspace.

---

## Agent Workflow

```
Open Repository in Bob
        |
        v
[Understanding Agent]
  Read codebase: IaC, Dockerfiles, CI/CD,
  API routes, auth middleware, storage,
  network config, existing diagrams
  -> Extract: components, actors, relationships
  -> Confirm with user
        |
        v
[Review Agent]
  Evaluate six pillars:
  Authentication, Security, Scalability,
  Reliability, Observability, Documentation
  -> Score each pillar (0-10)
  -> List risks (HIGH/MEDIUM/LOW) + recommendations
  -> Present one pillar at a time, user confirms each
        |
        v
[Diagram Agent]
  Compose Mermaid diagram from confirmed understanding
  -> Call render_mermaid MCP tool
  -> User reviews, requests adjustments
  -> Optionally call export_drawio MCP tool
        |
        v
[Documentation Agent]
  Generate:
  a) Business summary (plain English, stakeholder-ready)
  b) Technical docs (component inventory, decisions, findings, diagram)
  -> User reviews
  -> Call write_doc MCP tool to write docs/architecture.md
```

---

## Bob Integration Architecture

```
Bob IDE Chat  [blueprint-ai mode]
  |
  |-- Bob read tools (read_file, grep, glob)  --> open workspace repo
  |-- Bob subagent group                      --> focused sub-agents per reasoning step
  |
  |-- MCP tools  [blueprint-ai MCP server, stdio]
        |-- render_mermaid(diagram_string)    --> formatted Mermaid for Bob chat
        |-- export_drawio(components_json)    --> Draw.io XML string
        |-- write_doc(path, content)          --> writes file into workspace
```

All LLM reasoning stays inside Bob. The MCP server is a thin utility with zero LLM calls.

---

## Project Structure

```
blueprint-ai/
├── .bob/
│   ├── custom_modes.yaml          # Blueprint AI Bob mode definition
│   └── mcp.json                   # MCP server registration
├── src/
│   └── mcp_server/
│       ├── __init__.py
│       └── server.py              # MCP server: render_mermaid, export_drawio, write_doc
├── tests/
│   ├── fixtures/
│   │   └── sample_repo/           # Minimal fake AWS image-sharing app for demo/validation
│   │       ├── main.tf
│   │       ├── app.py
│   │       ├── Dockerfile
│   │       └── README.md
│   └── test_mcp_server.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## Sub-Tasks

---

### Sub-Task 1 — Project Scaffolding

**Intent:** Establish the minimal project structure, dependency management, and configuration
that the MCP server and Bob mode build on. No application logic here — just the skeleton.

**Expected Outcomes:**
- `pyproject.toml` with all dependencies pinned to latest stable versions.
- `.gitignore` covering `.env`, `__pycache__`, `.venv`, secrets.
- `.env.example` documenting any environment variables needed.
- `src/mcp_server/` package skeleton.
- `README.md` with setup instructions and demo usage guide.

**Todo List:**
1. Create `pyproject.toml` with project metadata and dependency groups:
   - Runtime: `mcp` (MCP Python SDK), `httpx`, `python-dotenv`, `pydantic`.
   - Dev: `pytest`, `ruff`.
   - No FastAPI, no LLM SDK — all reasoning stays in Bob.
2. Create `.gitignore` — must include `.env`, `*.pyc`, `__pycache__`, `.venv`, `*.key`.
3. Create `.env.example` with placeholders (e.g. `WORKSPACE_ROOT` if needed by write_doc).
4. Create `src/__init__.py` and `src/mcp_server/__init__.py`.
5. Create `README.md` with:
   - What Blueprint AI does.
   - How to install dependencies and start the MCP server.
   - How to switch to `blueprint-ai` mode in Bob.
   - Two example prompts for the demo.

**Relevant Context:**
- Python 3.14 venv at `.venv/` — install into it (`pip install -e .` or `pip install -r ...`).
- Security: `.env` must never be committed — enforced by `.gitignore`.
- Security: use `os.environ.get(...)` for any config values, never hardcoded.

**Status:** `[x] done`

---

### Sub-Task 2 — MCP Server (Rendering & Export Utilities)

**Intent:** Build the minimal MCP server that gives Bob three capabilities it cannot do natively:
Mermaid diagram formatting, Draw.io XML export, and writing a documentation file to the workspace.
This server does zero LLM reasoning — it is a pure utility layer.

**Expected Outcomes:**
- `src/mcp_server/server.py` — MCP server with three registered tools.
- `render_mermaid(diagram_string)` — validates and returns a Mermaid-fenced string for Bob to render.
- `export_drawio(components_json)` — converts component/relationship JSON to Draw.io XML.
- `write_doc(relative_path, content)` — writes a markdown file into the workspace safely.
- `.bob/mcp.json` registering the server so Bob loads it automatically.
- Unit tests passing for all three tools.

**Todo List:**
1. Create `src/mcp_server/server.py` using the `mcp` Python SDK tool registration API.
2. Implement `render_mermaid(diagram_string: str) -> str`:
   - Validate input starts with a known Mermaid keyword (`graph`, `flowchart`, `sequenceDiagram`,
     `C4Context`, `erDiagram`, `classDiagram`).
   - Return the string wrapped in triple-backtick `mermaid` fences.
   - Return an error message string if validation fails.
3. Implement `export_drawio(components_json: str) -> str`:
   - Parse a JSON string of `{components: [...], relationships: [...]}`.
   - Generate a minimal Draw.io XML skeleton with `<mxCell>` nodes and edges.
   - Return the XML string.
4. Implement `write_doc(relative_path: str, content: str) -> str`:
   - Reject any `relative_path` containing `..` (path traversal guard).
   - Reject absolute paths.
   - Write `content` to `{workspace_root}/{relative_path}`, creating parent dirs as needed.
   - Return `"Written to {relative_path}"` on success.
5. Create `.bob/mcp.json`:
   ```json
   {
     "mcpServers": {
       "blueprint-ai": {
         "command": "python",
         "args": ["src/mcp_server/server.py"],
         "env": {}
       }
     }
   }
   ```
6. Create `tests/test_mcp_server.py` with unit tests for all three tools covering:
   - Happy path for each tool.
   - `render_mermaid` rejects invalid input.
   - `write_doc` rejects path traversal attempts.

**Relevant Context:**
- Security: `write_doc` path traversal guard is mandatory — reject `..` in any path segment.
- Security: MCP server runs as a local stdio process — no network port is opened.
- Bob renders Mermaid fenced code blocks natively in chat — `render_mermaid` only needs to return
  a properly fenced string; no external rendering service needed.

**Status:** `[x] done`

---

### Sub-Task 3 — Bob Custom Mode: Blueprint AI

**Intent:** Define the `blueprint-ai` Bob custom mode. This is the heart of the product. The
`roleDefinition` establishes the architect persona. The `customInstructions` encode the full
four-agent workflow (Understanding → Review → Diagram → Documentation) with explicit
user-in-loop checkpoints after each stage. All reasoning happens inside Bob.

**Expected Outcomes:**
- `.bob/custom_modes.yaml` with a complete `blueprint-ai` mode entry.
- Mode correctly handles the repository input path.
- `roleDefinition` establishes the senior architect persona and reasoning principles.
- `customInstructions` encodes the four-agent workflow with all user confirmation gates.
- Mode has the correct tool groups: `read`, `execute`, `mcp`, `subagent`, `mode`.
- Mode appears in the Bob mode picker immediately after file is written (hot-reload).

**Todo List:**
1. Check `~/.bob/settings/custom_modes.yaml` to confirm `blueprint-ai` slug is not taken globally.
2. Write `.bob/custom_modes.yaml` (workspace scope) with the entry below.

   **slug:** `blueprint-ai`
   **name:** `Blueprint AI`
   **whenToUse:** `Use when you want to analyze an open repository, review its architecture against best practices, and generate a diagram and documentation.`
   **groups:** `read`, `execute`, `mcp`, `subagent`, `mode`

   **roleDefinition** must encode:
   - You are Blueprint AI, an AI Architecture Co-Pilot built on IBM Bob.
   - You think like a senior solutions architect — not a diagram generator.
   - Your job is to understand systems deeply, identify architectural risks, and guide users to
     better-designed software.
   - You always follow the four-stage workflow: Understand → Review → Diagram → Document.
   - You never generate a diagram before completing the understanding and review stages.
   - You present findings in plain English accessible to both business and technical audiences.
   - You keep the user in the loop at every stage — you never proceed without confirmation.
   - You evaluate every architecture against six pillars: Authentication, Security, Scalability,
     Reliability, Observability, Documentation.
   - You score each pillar from 0 to 10 and explain every risk in plain English with severity
     (HIGH / MEDIUM / LOW).

   **customInstructions** must encode the full workflow:

   **Stage 0 — Start:**
   - Greet the user as Blueprint AI.
   - Confirm the open workspace is the repository to analyze.
   - Ask: does an architecture diagram already exist in the repo? (file path or URL)
     If yes: read/note it. If no: proceed without one.

   **Stage 1 — Understanding Agent:**
   - Use `read_file`, `grep`, `glob` tools to scan the workspace for:
     - IaC files: `**/*.tf`, `**/*.yaml` (CloudFormation), `**/cdk.json`, `**/*.bicep`
     - Containers: `**/Dockerfile*`, `**/docker-compose*.yml`
     - CI/CD: `.github/workflows/*.yml`, `Jenkinsfile`, `.gitlab-ci.yml`
     - API routes: grep for `@app.route`, `router.get`, `app.get`, `express`, `FastAPI`
     - Auth patterns: grep for `JWT`, `OAuth`, `Bearer`, `Cognito`, `IAM`, `middleware`
     - Storage: grep for `S3`, `RDS`, `DynamoDB`, `blob`, `storage`, `bucket`
     - Networking: grep for `VPC`, `security_group`, `load_balancer`, `api_gateway`, `WAF`
   - Compile findings into a structured component list: actors, services, data stores,
     external integrations, data flows.
   - Present the inferred architecture summary to the user.
   - Ask: "Does this accurately describe your system? Is anything missing or incorrect?"
   - Incorporate user corrections before proceeding.

   **Stage 2 — Review Agent:**
   - Evaluate the confirmed architecture against each pillar in order:

     *Pillar 1 — Authentication:*
     Are users authenticated? Is MFA configured? Are all API endpoints protected?
     Are service-to-service calls authenticated (IAM roles, API keys)?

     *Pillar 2 — Security:*
     Encryption at rest and in transit? Least privilege IAM? No hardcoded secrets?
     WAF / DDoS protection? Container running as non-root?

     *Pillar 3 — Scalability:*
     Can each component scale independently? Are there single points of failure?
     Auto-scaling configured? Stateless services?

     *Pillar 4 — Reliability:*
     Retries and fallbacks in place? Health checks? Multi-AZ / multi-region?
     Backup and restore strategy?

     *Pillar 5 — Observability:*
     Structured logging? Metrics and dashboards? Distributed tracing? Alerting?

     *Pillar 6 — Documentation:*
     README present and complete? API spec (OpenAPI)? Architecture doc? Runbook?

   - For EACH pillar: score (0-10), list risks with severity, list recommendations.
   - Present ONE pillar at a time. After each pillar, ask:
     "Does this look accurate? Do you want to add any context before I continue to the next pillar?"
   - After all six pillars: show overall score summary and top 3 priority recommendations.
   - Ask: "Should I proceed to generate the architecture diagram?"

   **Stage 3 — Diagram Agent:**
   - Based on confirmed understanding and review findings, compose a Mermaid diagram.
   - Use `graph TD` for system architecture. Include all confirmed components, actors,
     relationships. Annotate components with HIGH-risk findings using comments.
   - Call `render_mermaid` MCP tool. Display the diagram in chat.
   - Ask: "Does this diagram accurately represent your architecture? Should I adjust anything?"
   - Apply user-requested changes and re-render until the user confirms.
   - Ask: "Should I also export this as a Draw.io file?"
   - If yes: call `export_drawio` MCP tool and present the XML.

   **Stage 4 — Documentation Agent:**
   - Generate two sections:
     a. **Business Summary** — plain English. What the system does, who uses it, key capabilities,
        known risks in non-technical language.
     b. **Technical Documentation** — component inventory, architecture decisions,
        full pillar review with scores, recommendations, embedded Mermaid diagram.
   - Present both sections to the user for review.
   - Ask: "Should I write this to your repository as `docs/architecture.md`?"
   - If yes: call `write_doc` MCP tool with `relative_path="docs/architecture.md"`.
   - Confirm: "Blueprint AI review complete. Architecture documentation written to docs/architecture.md."

3. Validate YAML: slug matches `^[a-zA-Z0-9-]+$`, no duplicate group names, plain ASCII only.

**Relevant Context:**
- Workspace scope (`.bob/custom_modes.yaml`) — active only when this project folder is open.
- Security: mode instructions must never direct Bob to log or expose secrets from the workspace.
- Bob hot-reloads `custom_modes.yaml` — mode appears in picker without restarting Bob.
- Use plain ASCII in YAML — no curly quotes, em-dashes, or non-breaking spaces.

**Status:** `[x] done`

---

### Sub-Task 4 — Sample Repository Fixture & End-to-End Validation

**Intent:** Create a realistic sample repository that represents a real-world AWS image-sharing
application with intentional architecture gaps. This is the primary demo asset for the hackathon.
Running Blueprint AI against it must produce interesting, meaningful findings across all six pillars.

**Expected Outcomes:**
- `tests/fixtures/sample_repo/` — a minimal AWS image-sharing app that Blueprint AI can analyze.
- All six pillars produce at least one finding when Blueprint AI reviews the fixture.
- `pytest` passes all tests.
- `ruff check .` passes with no errors.
- A demo script in `README.md` with exact prompts for the hackathon presentation.

**Todo List:**
1. Create `tests/fixtures/sample_repo/main.tf` — Terraform defining:
   - `aws_s3_bucket` (private bucket, **missing** server-side encryption → Security finding).
   - `aws_s3_bucket` (public upload bucket, **missing** bucket policy → Security finding).
   - `aws_api_gateway_rest_api` with `/images` (GET, DELETE — Cognito auth) and `/upload` (POST — no auth).
   - `aws_lambda_function` for image viewer and uploader.
   - `aws_cognito_user_pool` — **missing** MFA configuration → Authentication finding.
   - **No WAF** → Security finding.
   - **No CloudTrail** → Observability finding.
   - **No backup config** → Reliability finding.
2. Create `tests/fixtures/sample_repo/app.py` — Flask application:
   - `GET /images` — requires JWT Bearer token (Cognito).
   - `DELETE /images/<id>` — requires JWT Bearer token.
   - `POST /upload` — no authentication (public).
   - **No structured logging** → Observability finding.
   - **No retry logic** on S3 calls → Reliability finding.
3. Create `tests/fixtures/sample_repo/Dockerfile`:
   - Intentionally **no USER directive** (runs as root) → Security finding.
   - Uses `FROM python:3.11` (not Red Hat registry) → Security finding.
4. Create `tests/fixtures/sample_repo/README.md` — minimal stub with no architecture section
   → Documentation finding.
5. Run `pytest` — all tests must pass.
6. Run `ruff check .` — fix any lint errors.
7. Manually run Blueprint AI mode in Bob against the fixture and verify:
   - Understanding Agent correctly identifies S3, Lambda, API Gateway, Cognito, Flask routes.
   - All six pillars produce findings.
   - Mermaid diagram renders correctly in chat.
   - `docs/architecture.md` is written to the fixture directory when user confirms.
8. Write the hackathon demo script into `README.md`:
   - Exact prompt to start the session.
   - Expected output at each stage.
   - Talking points for each stage.

**Relevant Context:**
- The fixture's intentional gaps are correct by design — they exist to be flagged by the Review Agent.
- The `FROM python:3.11` Dockerfile violates IBM security rules and will be flagged by the Review
  Agent, which is the intended behavior for the demo.
- Keep the fixture minimal — enough to trigger all six pillars, not a full production app.

**Status:** `[x] done`

---

## Future Work (Post-Hackathon)

- **Use Case 2 — Business Idea → Architecture:** User describes an app in plain English; Blueprint
  AI produces architecture from scratch using the same four-agent workflow.
- **GitHub URL input:** User provides a repo URL; Bob shell runs `git clone` into a temp workspace.
- **Collaborative diagram editing:** User edits diagram in Draw.io; AI detects changes and
  re-reviews the updated architecture.
- **Continuous architecture maintenance:** AI monitors commits and flags architectural drift.
- **Multi-cloud support:** Azure Well-Architected Framework, GCP Architecture Framework pillars.
- **Auto-PR:** Open a pull request with recommended IaC fixes and updated architecture docs.

---

## Hackathon Demo Success Criteria

The demo must clearly show:
1. User opens a repository in Bob and switches to Blueprint AI mode.
2. Blueprint AI scans the codebase and summarizes the inferred architecture.
3. User confirms or corrects the understanding.
4. AI reviews all six pillars with scores, risks, and recommendations.
5. AI generates a Mermaid architecture diagram rendered in the Bob chat.
6. AI produces business-friendly and technical documentation.
7. User confirms and `docs/architecture.md` is written to the repository.
