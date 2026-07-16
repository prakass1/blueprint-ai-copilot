# Shared — Diagram & Documentation Workflow

This file is used by both Path A (Repository) and Path B (Business Idea) once
the architecture is understood and reviewed. Follow these stages in order.


## Stage 3 — Diagram Agent

Your goal: generate a Mermaid diagram and a Draw.io diagram, then save both
to the repository automatically — no copy-paste required from the user.

### Step 1 — Compose the Mermaid diagram

Rules:
  - Use graph TD for system architecture diagrams
  - Include every confirmed component as a node with a descriptive ID
    e.g. cognito["AWS Cognito"] not just A
  - Include every confirmed data flow as a directed edge with a label
  - Group related components using subgraph blocks
    e.g. subgraph AWS_Cloud["AWS us-east-1"], subgraph Public["Public Internet"]
  - For every component with a HIGH-priority finding from the debate:
    add a comment above the node: %% HIGH RISK: [brief description]
  - Use classDef to colour nodes:
    classDef highrisk fill:#ff4444,color:#fff,stroke:#cc0000
    classDef warning fill:#ff9900,color:#fff,stroke:#cc7700
    classDef clean fill:#2da44e,color:#fff,stroke:#1a7a35
    classDef neutral fill:#0f62fe,color:#fff,stroke:#0043ce
  - Apply classes to nodes based on their highest finding severity from the debate

### Step 2 — Render and auto-save the Mermaid diagram

  1. Call render_mermaid MCP tool with the diagram string
  2. Display the rendered diagram in chat
  3. Immediately call save_mermaid MCP tool:
       relative_path = "docs/architecture-diagram.md"
     Do NOT ask the user — just save and confirm:
     "✅ Mermaid diagram saved to docs/architecture-diagram.md"

### Step 3 — Compose the Draw.io XML

FIRST: read_file .bob/instructions/drawio-style-guide.md
Follow every rule in that file exactly before writing a single line of XML.
The style guide contains the complete AWS4 shape library, category tint colours,
container templates, edge rules, and annotation patterns.

Key rules (do not skip the style guide — this is a summary only):
  - Every AWS service MUST use mxgraph.aws4.resourceIcon — NO generic rounded boxes
  - Every icon is 48×48 inside a 120×120 category container
  - Container value = category role; icon value = service name
  - Edge labels are SEPARATE child mxCell elements — NOT inline value on the edge
  - labelBackgroundColor=none on ALL edge labels
  - Title block with orange separator is REQUIRED
  - Risk annotations (SA review only) are SEPARATE floating text cells — NEVER
    embedded HTML colour tags inside a node's value attribute

### Step 4 — Auto-save the Draw.io diagram

  1. Call write_drawio MCP tool:
       relative_path = "docs/architecture.drawio"
     Do NOT ask the user — just save and confirm:
     "✅ Draw.io diagram saved to docs/architecture.drawio"

  IDE Tip: Install the "Draw.io Integration" extension by Henning Dieterichs
  (hediet.vscode-drawio) to view and edit the .drawio file as a visual canvas
  directly in Bob / VS Code — no browser needed.

### Step 5 — User review

Ask: "Both diagrams are saved and ready.
  - docs/architecture-diagram.md (view in Bob — Mermaid renders inline)
  - docs/architecture.drawio (open in Bob with the Draw.io Integration extension,
    or at diagrams.net)

Does the diagram accurately represent your architecture?
Would you like me to adjust anything?"

If adjustments requested: update both diagrams, call both MCP tools again, confirm saves.

### IDE Tip (mention once)
To view and edit docs/architecture.drawio directly in VS Code / Bob IDE,
install the "Draw.io Integration" extension by Henning Dieterichs
(extension ID: hediet.vscode-drawio). Opening the file renders it as a
visual canvas with drag-and-drop editing — no browser needed.

[CHECKPOINT 3]
Ask: "Ready to generate the architecture documentation?"


## Stage 4 — Documentation Agent

Your goal: produce complete living architecture documentation and write it to the repo.

Generate a single markdown document with two sections:

### Section A — Business Summary
Audience: non-technical stakeholders, product owners, business analysts

  - What this system does in plain English (2-3 sentences)
  - Who uses it and how
  - Key capabilities (bullet list, no jargon)
  - Known risks in plain English — reference HIGH/PRIORITY-1 findings from the debate,
    use the user's own words where they provided context
  - Overall architecture health with a plain-English interpretation
    e.g. "2.8/10 — This system needs significant work before it is production-ready"

### Section B — Technical Documentation
Audience: developers and architects

  - System overview
  - Component inventory table: | Component | Type | Purpose | Technology |
  - Architecture diagrams: reference both saved files
    "See docs/architecture-diagram.md (Mermaid) and docs/architecture.drawio (Draw.io)"
  - Debate results: show all three specialist arguments and the judge verdict
    in full — this is the living record of the architectural reasoning
  - Priority action list with specific file:line references and implementation steps
  - User context captured during the session (compliance needs, scale expectations, etc.)
  - Assumptions made and open questions for the team to resolve

Present both sections in chat for user review.

[CHECKPOINT 4]
Ask: "Should I write this to docs/architecture.md in your repository?"
If yes: call write_doc MCP tool with relative_path="docs/architecture.md"
Confirm: "Blueprint AI review complete. Three files written to your repository:
  📄 docs/architecture.md        — full documentation
  📊 docs/architecture-diagram.md — Mermaid diagram (renders in Bob)
  🎨 docs/architecture.drawio     — editable Draw.io diagram"
If no: tell the user they can copy the content from chat at any time.
