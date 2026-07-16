# Blueprint AI

**AI Architecture Co-Pilot for IBM Bob**

Blueprint AI is a custom Bob IDE mode that thinks like a senior architect. Point it at any open repository and it will:

1. **Understand** the system — scan IaC, code, containers, CI/CD to extract components, actors, and relationships.
2. **Review** the architecture — evaluate six well-architected pillars (Authentication, Security, Scalability, Reliability, Observability, Documentation) with scores and risk findings.
3. **Diagram** — generate a Mermaid architecture diagram rendered directly in Bob chat.
4. **Document** — produce a business-friendly summary and technical documentation, written to `docs/architecture.md` in your repo on confirmation.

> Existing AI: Code → Diagram
> Blueprint AI: Code → Understand → Review → Improve → Diagram → Documentation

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
│   │   └── sample_repo/           # Minimal AWS image-sharing app for demo/validation
│   └── test_mcp_server.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## Setup

### 1. Install dependencies

```bash
pip install -e ".[dev]"
```

### 2. Configure environment (optional)

```bash
cp .env.example .env
# Edit .env — set WORKSPACE_ROOT if the MCP server runs from a different directory
```

### 3. Start the MCP server

The MCP server is registered in `.bob/mcp.json` and Bob starts it automatically as a stdio process. No manual startup needed.

If you want to run it manually for debugging:

```bash
python src/mcp_server/server.py
```

### 4. Switch to Blueprint AI mode in Bob

Open the mode picker in Bob and select **Blueprint AI**. The mode appears immediately after `.bob/custom_modes.yaml` is written (hot-reload, no restart needed).

---

## Usage

### Starting a session

Switch to **Blueprint AI** mode in Bob and type:

```
Analyze this repository
```

Blueprint AI will:
- Ask if an architecture diagram exists in the repo
- Scan the codebase
- Walk you through all six review pillars one at a time
- Generate a Mermaid diagram
- Write documentation to `docs/architecture.md` on your confirmation

### Example prompts

```
Analyze this repository and review its architecture
```

```
Review the architecture of this project against AWS well-architected principles
```

---

## MCP Tools

The MCP server exposes three tools that Blueprint AI calls during its workflow:

| Tool | Purpose |
|------|---------|
| `render_mermaid(diagram_string)` | Validates and formats a Mermaid diagram for Bob chat rendering |
| `export_drawio(components_json)` | Converts component/relationship JSON to Draw.io XML |
| `write_doc(relative_path, content)` | Writes a markdown file into the open workspace |

---

## Six Well-Architected Pillars

Blueprint AI scores each pillar 0–10 and lists risks as HIGH / MEDIUM / LOW:

| Pillar | Key Questions |
|--------|--------------|
| **Authentication** | Users authenticated? MFA? All endpoints protected? Service-to-service auth? |
| **Security** | Encryption at rest/transit? Least privilege? No hardcoded secrets? WAF? Non-root containers? |
| **Scalability** | Independent scaling? No single points of failure? Auto-scaling? Stateless services? |
| **Reliability** | Retries/fallbacks? Health checks? Multi-AZ? Backup strategy? |
| **Observability** | Structured logging? Metrics? Distributed tracing? Alerting? |
| **Documentation** | README complete? API spec? Architecture doc? Runbook? |

---

## Demo Script (Hackathon)

### Setup
1. Open `tests/fixtures/sample_repo/` as the workspace in Bob.
2. Switch to **Blueprint AI** mode.

### Prompt 1 — Start analysis
```
Analyze this repository
```
**Expected:** Blueprint AI scans the repo and lists: S3 (private + public), API Gateway, Lambda (viewer + uploader), Cognito user pool, Flask routes (`/images`, `/upload`).

### Prompt 2 — Confirm understanding
```
Yes, that's correct. Proceed with the architecture review.
```
**Expected:** Blueprint AI walks through all six pillars, surfacing findings like missing MFA on Cognito, missing S3 encryption, root-running container, no CloudTrail, no structured logging, missing architecture docs.

### Prompt 3 — Generate diagram
```
Yes, generate the architecture diagram.
```
**Expected:** A Mermaid `graph TD` diagram renders in the Bob chat showing all components and relationships, with HIGH-risk items annotated.

### Prompt 4 — Write documentation
```
Yes, write the documentation to docs/architecture.md.
```
**Expected:** `docs/architecture.md` is written with business summary + technical review.

### Talking points
- **Stage 1:** "Notice how Blueprint AI scanned IaC, code, and containers — not just README files."
- **Stage 2:** "Six pillars, scored 0–10. The user confirms each one — they're in the loop, not just watching."
- **Stage 3:** "The diagram is generated *after* understanding and review — not before."
- **Stage 4:** "Living documentation written directly into the repository."

---

## Running Tests

```bash
pytest
```

## Linting

```bash
ruff check .
ruff format .
```

---

## Future Work

- Business Idea → Architecture (Use Case 2)
- GitHub URL input via Bob shell (`git clone` + analyze)
- Collaborative diagram editing with AI re-review on changes
- Multi-cloud support (Azure Well-Architected, GCP Architecture Framework)
- Auto-PR with recommended IaC fixes and updated architecture docs
