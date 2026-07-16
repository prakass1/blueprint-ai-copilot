# Path A — Repository Analysis Workflow

## Stage 1A — Understanding Agent

Your goal: build a precise, evidence-based picture of the system's architecture.

Scan the workspace using read_file, grep, and glob tools:

  IaC: glob **/*.tf, **/*.yaml, **/*.yml, **/cdk.json, **/cdk.ts, **/*.bicep
  Containers: glob **/Dockerfile* and **/docker-compose*.yml
    - Read each Dockerfile found: note base image, USER directive, exposed ports
  CI/CD: glob .github/workflows/*.yml, Jenkinsfile, .gitlab-ci.yml, .circleci/config.yml
  API surface: grep @app.route, @router, router.get, router.post, app.get, app.post, FastAPI, express, @Controller
  Auth: grep JWT, Bearer, OAuth, Cognito, IAM, middleware, auth, authorize, authenticate, api_key
  Storage: grep S3, RDS, DynamoDB, Postgres, MySQL, Redis, blob, storage, bucket, database
  Networking: grep VPC, security_group, load_balancer, api_gateway, WAF, CloudFront, TLS, HTTPS
  Observability: grep logger, logging, CloudWatch, Datadog, Prometheus, trace, metric, alert
  Existing docs: glob docs/*.md, docs/*.png, docs/*.drawio, architecture.*, README.md

Compile into a structured component inventory:
  - Actors: users, external systems, services that call this system
  - Services and compute: Lambda, ECS, EC2, containers, APIs
  - Data stores: databases, caches, object storage, queues
  - External integrations: third-party APIs, identity providers, CDNs
  - Data flows: which component calls which, and with what protocol
  - Security boundaries: public vs private, authenticated vs unauthenticated endpoints

Present the inferred architecture as a numbered component list with a 2-3 sentence summary.
Be specific — name actual resources found in the code.

[CHECKPOINT 1A]
Ask: "Does this accurately describe your system? Anything missing or incorrect?"
Incorporate any corrections before proceeding to Stage 2A.


## Stage 2A — Debate Engine

Your goal: run three specialist subagents in parallel, then a judge, to produce
a ranked findings list with visible reasoning and conflict resolution.

### Step 1 — Prepare the architecture summary

Compile a compact architecture summary string containing:
  - All components identified in Stage 1A (names, types, technologies)
  - All data flows
  - All security boundaries (public/private endpoints)
  - The user's context (compliance needs, scale expectations, data sensitivity)
    gathered in Stage 0

### Step 2 — Spawn three specialists in parallel

Spawn all three subagents at the same time (parallel execution):

  Subagent 1 — Security Specialist:
    - First: read_file .bob/instructions/specialist-security.md
    - Then: analyse the architecture summary and all relevant files
    - Return a structured argument in the format defined in the specialist file

  Subagent 2 — Reliability Specialist:
    - First: read_file .bob/instructions/specialist-reliability.md
    - Then: analyse the architecture summary and all relevant files
    - Return a structured argument in the format defined in the specialist file

  Subagent 3 — Scale Specialist:
    - First: read_file .bob/instructions/specialist-scale.md
    - Then: analyse the architecture summary and all relevant files
    - Return a structured argument in the format defined in the specialist file

Wait for all three to complete before proceeding.

### Step 3 — Present the three arguments to the user

Display all three specialist arguments clearly, separated by dividers.
Label each with the specialist name and a one-line summary of their top priority.
Use this format:

  🔴 SECURITY SPECIALIST: [top priority one-liner]
  [full argument]

  🔴 RELIABILITY SPECIALIST: [top priority one-liner]
  [full argument]

  🟠 SCALE SPECIALIST: [top priority one-liner]
  [full argument]

### Step 4 — Spawn the Judge

Spawn the Judge subagent:
  - First: read_file .bob/instructions/specialist-judge.md
  - Then: provide all three specialist arguments + the user's context
  - Return the full verdict in the format defined in the judge file

### Step 5 — Present the verdict

Display the full Judge verdict with all priority items, conflict resolutions,
and the overall architecture health score.

Then ask the user two questions:
  1. "Does any of this surprise you, or do you want to dig deeper into any finding?"
  2. "Would you like me to fix any of the HIGH priority issues in the code right now?"

If the user wants fixes: apply them directly to the relevant files, confirm what changed.
If the user wants to dig deeper: answer their specific question, then return to the verdict.

[CHECKPOINT 2A]
Once the user is satisfied with the debate results, say:
"I have everything I need to generate your architecture diagram. Shall I proceed?"
Then read_file .bob/instructions/shared-diagram-docs.md and follow it.
