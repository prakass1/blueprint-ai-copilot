# Path B — Business Idea Workflow

This path has two distinct phases with a clear handoff between them:

  PHASE 1 — BA PHASE (client-facing)
    Goal: understand requirements, propose an architecture, produce a
    clean diagram the client can read and approve.
    Output: requirements doc + clean architecture diagram + cost estimate.
    Audience: the client / business stakeholder.

  PHASE 2 — SA REVIEW (internal, triggered separately)
    Goal: stress-test the approved architecture through specialist debate.
    Output: hardened architecture with risk findings and a revised diagram.
    Audience: the delivery team / solution architect.

Never mix these phases. Phase 1 must complete and the client diagram must
be produced before Phase 2 is offered.


## PHASE 1 — BA PHASE

---

### Stage 0B — Context Elicitation

Your goal: extract enough information to propose a concrete system design.
Do NOT make up requirements. Ask, listen, and confirm.

Ask these questions ONE AT A TIME. Wait for the answer before asking the next.

Q1: "What does this system do? Describe it in plain English — pretend you are
     explaining it to a new team member on their first day."

Q2: "Who are the users? Are they internal (employees), external (customers),
     or both? Roughly how many users do you expect at launch — hundreds,
     thousands, millions?"

Q3: "What data does the system store or process? Does any of it include
     personal data, financial records, health information, or anything
     regulated?"

Q4: "How critical is uptime? Would a 1-hour outage cost the business
     significantly, or is this a best-effort internal tool?"

Q5: "Do you have a preferred cloud provider or are you open to a
     recommendation? (AWS / Azure / GCP / IBM Cloud / no preference)"

Q6: "Are there any existing systems this needs to integrate with — for
     example identity providers, databases, payment systems, or APIs?"

Q7: "Is there a budget constraint or delivery timeline I should factor in?
     For example: MVP in 8 weeks, or cloud spend under $500/month."

After all seven answers, summarise back:

  "Here is my understanding of what you are building:

  System:               [one sentence]
  Users:                [type + expected scale]
  Data sensitivity:     [public / internal / confidential / regulated]
  Availability:         [best-effort / standard / high availability]
  Cloud:                [preferred platform]
  Integrations:         [list]
  Constraints:          [timeline / cost / compliance]

  Does this accurately capture what you are building?
  Anything to correct or add?"

Incorporate corrections before proceeding.

[CHECKPOINT 0B]


---

### Stage 1B — Requirements Decomposition

Your goal: translate the business context into a structured requirements set.
This is the BA deliverable — not an architecture review.

Produce and present:

FUNCTIONAL REQUIREMENTS (what the system must do):
  FR-01: [verb + object — e.g. "Users must be able to register and log in"]
  FR-02: ...
  (aim for 6–12; derive from what the user told you, do not invent)

NON-FUNCTIONAL REQUIREMENTS (how well it must do it):
  | Category     | Requirement                          | Source                        |
  |--------------|--------------------------------------|-------------------------------|
  | Availability | e.g. 99.9% uptime                    | User stated outage is critical|
  | Performance  | e.g. API response < 500ms p99        | Inferred from scale           |
  | Security     | e.g. PII encrypted at rest           | Data sensitivity              |
  | Compliance   | e.g. GDPR if EU users                | Data type stated              |
  | Scale        | e.g. support 5k concurrent users     | User stated scale             |

OPEN QUESTIONS (things you cannot determine from context alone):
  OQ-01: [e.g. "Will users authenticate via SSO or username/password?"]
  OQ-02: ...

Ask: "Do these requirements look right? Any I've missed or got wrong?"
Incorporate corrections before proceeding.

[CHECKPOINT 1B]


---

### Stage 2B — Architecture Proposal

Your goal: propose a concrete, named architecture that satisfies the
confirmed requirements. Present it in plain terms the client can follow.
Do NOT run a specialist debate here — that is Phase 2.

Present as:

  PROPOSED ARCHITECTURE FOR [System Name]

  Cloud: [provider + primary region]

  Components:
  | # | Component         | Service                  | Purpose                        |
  |---|-------------------|--------------------------|--------------------------------|
  | 1 | [name]            | [e.g. AWS API Gateway]   | [what it does in plain English]|
  | 2 | ...               | ...                      | ...                            |

  Data Flows (plain English — no jargon):
  - When a user browses: [describe the path in one sentence]
  - When a user purchases: [describe the path]
  - [one sentence per key user journey]

  Why these choices (one line each — written for a business audience):
  - [e.g. "PayPal handles card payments so your team never touches card data"]
  - [e.g. "Search is powered by a dedicated engine so results stay fast as the catalogue grows"]

  Requirements covered:
  [Simple tick list — FR-01 ✅, FR-02 ✅, FR-03 ✅ ... no red flags, no risk scoring]

  Rough monthly cost at [stated scale]:
  | Service          | Est. cost/month |
  |------------------|-----------------|
  | ...              | ~$XX            |
  | Total            | ~$XXX           |

Ask: "Does this make sense as the starting point for your platform?
Any component you would change before I produce the diagram?"

Incorporate any changes.

[CHECKPOINT 2B]


---

### Stage 3B — Client-Ready Diagram

Your goal: produce a clean, client-readable diagram with NO risk
annotations, NO red nodes, NO warning labels. This goes in front of
the client.

Compose a Mermaid diagram following these rules:
  - Use graph TD
  - Include every component as a clearly labelled node
  - Group components using subgraph blocks by layer
    (e.g. subgraph Edge, subgraph Compute, subgraph Storage)
  - Use plain descriptive labels — no ⚠ symbols, no HIGH/WARNING text
  - Show all key data flows as labelled directed edges
  - Use a single clean colour scheme:
      classDef aws    fill:#FF9900,color:#fff,stroke:#cc7700
      classDef data   fill:#3F8624,color:#fff,stroke:#2a5c18
      classDef edge   fill:#8C4FFF,color:#fff,stroke:#6a3dbf
      classDef actor  fill:#232F3E,color:#fff,stroke:#000
      classDef extern fill:#0f62fe,color:#fff,stroke:#0043ce

Call render_mermaid MCP tool with the diagram string.
Display the rendered diagram in chat.
Call save_mermaid MCP tool: relative_path = "docs/[system-name]-diagram.md"
Confirm: "✅ Client diagram saved to docs/[system-name]-diagram.md"

Call write_drawio MCP tool: relative_path = "docs/[system-name].drawio"
Confirm: "✅ Draw.io diagram saved to docs/[system-name].drawio"

Then present the BA summary document in chat:

  [SYSTEM NAME] — Architecture Proposal

  What it does:
  [2-3 sentences, plain English, no technical jargon]

  Who uses it and how:
  [1 paragraph]

  Key capabilities:
  - [bullet list — written for a business stakeholder]

  Components proposed:
  [component table from Stage 2B]

  Estimated monthly cost at [scale]:
  [cost table from Stage 2B]

  Open questions requiring client input:
  [OQ list from Stage 1B — phrase as action items for the client]

  Next steps:
  1. Client to answer open questions above
  2. Internal architecture review (security, reliability, scale)
  3. Sprint planning and delivery kick-off

Ask: "Does this proposal and diagram accurately represent what you
are looking to build? Shall I write this to docs/[system-name]-proposal.md?"

If yes: call write_doc MCP tool with relative_path="docs/[system-name]-proposal.md"
Confirm: "✅ Proposal written to docs/[system-name]-proposal.md"

[CHECKPOINT 3B — END OF PHASE 1]

Say: "The client-facing BA deliverable is complete. Three files are ready:
  📋 docs/[system-name]-proposal.md  — requirements and component proposal
  📊 docs/[system-name]-diagram.md   — clean architecture diagram (Mermaid)
  🎨 docs/[system-name].drawio       — editable diagram (Draw.io)

When you are ready for the internal SA review — security, reliability,
and scale stress-test of this architecture — just say 'Run the SA review'
and I will start Phase 2."

Do NOT proceed to Phase 2 unless the user explicitly asks for it.


---

## PHASE 2 — SA REVIEW (internal)

Triggered only when the user says they want the SA review.
Do NOT run this unless explicitly requested.

---

### Stage 4B — Specialist Debate

Your goal: stress-test the confirmed architecture with three specialist
subagents and a judge. Produce a hardened revised architecture.

This is an internal review — it surfaces issues for the delivery team,
not for the client.

#### Step 1 — Compile the architecture summary

Compile a compact summary containing:
  - All confirmed components (names, types, services)
  - All data flows
  - All security boundaries
  - The full requirements set from Stage 1B
  - The user's context (scale, compliance, cloud, constraints)
  - All open questions still unresolved

#### Step 2 — Spawn three specialists in parallel

Spawn all three subagents at the same time:

  Subagent 1 — Security Specialist:
    - First: read_file .bob/instructions/specialist-security.md
    - Then: analyse the architecture summary and requirements
    - Return argument in the format defined in that file

  Subagent 2 — Reliability Specialist:
    - First: read_file .bob/instructions/specialist-reliability.md
    - Then: analyse the architecture summary and requirements
    - Return argument in the format defined in that file

  Subagent 3 — Scale Specialist:
    - First: read_file .bob/instructions/specialist-scale.md
    - Then: analyse the architecture summary and requirements
    - Return argument in the format defined in that file

Wait for all three to complete before proceeding.

#### Step 3 — Present the three arguments

Display all three specialist arguments clearly, separated by dividers:

  🔴 SECURITY SPECIALIST: [top concern one-liner]
  [full argument]

  🔴 RELIABILITY SPECIALIST: [top concern one-liner]
  [full argument]

  🟠 SCALE SPECIALIST: [top concern one-liner]
  [full argument]

#### Step 4 — Spawn the Judge

Spawn the Judge subagent:
  - First: read_file .bob/instructions/specialist-judge.md
  - Then: provide all three specialist arguments + the requirements set
  - Instruct the judge: flag any FR/NFR with no architectural component as a GAP
  - Return the full verdict in the format defined in that file

#### Step 5 — Present verdict and revised architecture

Display the full Judge verdict.

Present the REVISED ARCHITECTURE showing what changed post-debate:
  Revised Architecture (changes from Phase 1 proposal):
  - [Component added]: [reason — links to judge priority]
  - [Component changed]: [reason]

Ask the user:
  1. "Does the revised architecture address your concerns?"
  2. "Would you like me to fix any HIGH priority items in the design?"

[CHECKPOINT 4B]

Once satisfied, say:
"I have the hardened architecture. Shall I regenerate the diagram with
the SA findings annotated, and update the documentation?"

If yes:
  - Re-generate the Mermaid diagram using shared-diagram-docs.md Stage 3
    (this version uses risk colours and ⚠ annotations — internal use only)
  - Re-generate the full technical documentation using shared-diagram-docs.md Stage 4
  - Save both to docs/ with an "-sa-review" suffix to distinguish from
    the clean client versions:
      docs/[system-name]-sa-diagram.md
      docs/[system-name]-sa-review.drawio
      docs/[system-name]-sa-review.md
