# Draw.io AWS4 Style Guide — Blueprint AI

Read this file in full BEFORE generating any Draw.io XML.
Every diagram you produce MUST follow these rules exactly.
Generic rounded boxes are NEVER acceptable — every AWS service MUST use an mxgraph.aws4 icon.

---

## Required XML Structure

Every diagram MUST use this wrapper — no exceptions:

```xml
<mxfile host="Electron" version="29.6.1">
  <diagram name="Page-1" id="diagram-1">
    <mxGraphModel dx="1200" dy="800" grid="0" gridSize="10" guides="1"
                  tooltips="1" connect="1" arrows="1" fold="1" page="0"
                  pageScale="1" pageWidth="1100" pageHeight="850"
                  math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- all shapes and edges here, parent="1" unless nested -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

For 13+ services: `pageWidth="1600" pageHeight="1200"`, horizontal spacing 220px, vertical 160px.

---

## Title Block (REQUIRED on every diagram)

```xml
<mxCell id="title-group" connectable="0" style="group;fontFamily=Helvetica;" value="" vertex="1" parent="1">
  <mxGeometry height="83" width="1200" x="50" y="30" as="geometry" />
</mxCell>
<mxCell id="title-text" style="text;html=1;resizable=1;points=[];autosize=1;align=left;verticalAlign=top;spacingTop=-4;fontSize=30;fontStyle=1;fontFamily=Helvetica;" value="ARCHITECTURE TITLE" vertex="1" parent="title-group">
  <mxGeometry height="42" width="800" as="geometry" />
</mxCell>
<mxCell id="subtitle-text" style="text;html=1;resizable=0;points=[];autosize=1;align=left;verticalAlign=top;spacingTop=-4;fontSize=16;fontFamily=Helvetica;" value="One-line description" vertex="1" parent="title-group">
  <mxGeometry height="25" width="800" x="5" y="40" as="geometry" />
</mxCell>
<mxCell id="title-separator" style="line;strokeWidth=2;html=1;fontSize=14;strokeColor=#FF9900;fontFamily=Helvetica;" value="" vertex="1" parent="title-group">
  <mxGeometry height="10" width="1190" x="5" y="70" as="geometry" />
</mxCell>
```

---

## Service Group Containers (120×120)

Every AWS service icon MUST be wrapped in a 120×120 category container.
Container `value` = functional role (e.g. "Compute", "Database"). Icon `value` = service name.
NEVER put the service name on the container. NEVER put the category on the icon.

```xml
<!-- Container -->
<mxCell id="svc-group-NAME" style="fillColor=TINT;strokeColor=STROKE;rounded=1;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=12;fontColor=STROKE;fontFamily=Helvetica;container=1;collapsible=0;shadow=1;strokeWidth=1.5;" value="Category" vertex="1" parent="1">
  <mxGeometry x="X" y="Y" width="120" height="120" as="geometry" />
</mxCell>
<!-- 48×48 icon inside at (36, 30) -->
<mxCell id="svc-NAME" style="sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor=#232F3E;fillColor=CATEGORY_COLOR;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=10;fontStyle=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.SHAPE_NAME;fontFamily=Helvetica;shadow=1;" value="Service Name&lt;div&gt;&lt;i&gt;description&lt;/i&gt;&lt;/div&gt;" vertex="1" parent="svc-group-NAME">
  <mxGeometry x="36" y="30" width="48" height="48" as="geometry" />
</mxCell>
```

---

## Category Tint Colours

| Category           | fillColor (tint) | strokeColor / CATEGORY_COLOR |
|--------------------|------------------|------------------------------|
| Compute            | `#FFF2E8`        | `#ED7100`                    |
| Database           | `#F5E6F7`        | `#C925D1`                    |
| Networking/API     | `#EDE7F6`        | `#8C4FFF`                    |
| Storage            | `#E8F5E9`        | `#3F8624`                    |
| App Integration    | `#FCE4EC`        | `#E7157B`                    |
| Security/Identity  | `#FFEBEE`        | `#DD344C`                    |
| AI/ML              | `#E0F2F1`        | `#01A88D`                    |
| General/Monitoring | `#F5F5F5`        | `#666666`                    |

---

## Common AWS4 Shape Names

| Service           | resIcon value                        |
|-------------------|--------------------------------------|
| API Gateway       | `mxgraph.aws4.api_gateway`           |
| Lambda            | `mxgraph.aws4.lambda`                |
| S3                | `mxgraph.aws4.s3`                    |
| CloudFront        | `mxgraph.aws4.cloudfront`            |
| DynamoDB          | `mxgraph.aws4.dynamodb`              |
| RDS               | `mxgraph.aws4.rds`                   |
| SQS               | `mxgraph.aws4.sqs`                   |
| SNS               | `mxgraph.aws4.sns`                   |
| EventBridge       | `mxgraph.aws4.eventbridge`           |
| Cognito           | `mxgraph.aws4.cognito`               |
| WAF               | `mxgraph.aws4.waf`                   |
| CloudWatch        | `mxgraph.aws4.cloudwatch`            |
| CloudTrail        | `mxgraph.aws4.cloudtrail`            |
| SES               | `mxgraph.aws4.ses`                   |
| Secrets Manager   | `mxgraph.aws4.secrets_manager`       |
| OpenSearch        | `mxgraph.aws4.opensearch_service`    |
| Step Functions    | `mxgraph.aws4.step_functions`        |
| ECS               | `mxgraph.aws4.ecs`                   |
| IAM               | `mxgraph.aws4.role`                  |
| VPC               | `mxgraph.aws4.vpc`                   |
| Users (actor)     | `mxgraph.aws4.users`                 |
| ElastiCache       | `mxgraph.aws4.elasticache`           |
| Kinesis           | `mxgraph.aws4.kinesis`               |
| Bedrock           | `mxgraph.aws4.bedrock`               |

---

## External Actors (users, PayPal, etc.)

Wrap every user or external actor in a visible container (for dark mode contrast):

```xml
<mxCell id="users-container" style="fillColor=#f5f5f5;strokeColor=light-dark(#666666,#D4D4D4);rounded=1;whiteSpace=wrap;html=1;verticalAlign=top;fontStyle=1;fontSize=12;fontColor=#333333;fontFamily=Helvetica;container=1;collapsible=0;shadow=1;strokeWidth=1;" value="Users" vertex="1" parent="1">
  <mxGeometry x="X" y="Y" height="98" width="107" as="geometry" />
</mxCell>
<mxCell id="users-icon" style="sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];outlineConnect=0;fontColor=#232F3E;fillColor=#232F3D;strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=12;fontStyle=0;aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.users;fontFamily=Helvetica;" value="" vertex="1" parent="users-container">
  <mxGeometry x="30" y="30" width="48" height="48" as="geometry" />
</mxCell>
```

For non-AWS external systems (e.g. PayPal), use a simple rounded container:
```xml
<mxCell id="paypal-container" style="fillColor=#dae8fc;strokeColor=#6c8ebf;rounded=1;whiteSpace=wrap;html=1;verticalAlign=middle;fontStyle=1;fontSize=12;fontFamily=Helvetica;" value="PayPal" vertex="1" parent="1">
  <mxGeometry x="X" y="Y" width="120" height="60" as="geometry" />
</mxCell>
```

---

## AWS Region / VPC Group Shapes

```xml
<!-- AWS Cloud boundary -->
<mxCell id="aws-cloud" style="points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_aws_cloud_alt;fillColor=light-dark(#232F3E0D,#232F3E0D);fillStyle=auto;strokeColor=#232F3E;verticalLabelPosition=top;verticalAlign=bottom;align=center;spacingTop=25;fontStyle=1;fontSize=13;fontFamily=Helvetica;" value="AWS eu-west-2" vertex="1" parent="1">
  <mxGeometry x="200" y="130" width="CLOUD_WIDTH" height="CLOUD_HEIGHT" as="geometry" />
</mxCell>

<!-- Region group (inside AWS Cloud) -->
<mxCell id="region-1" style="points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.group_region;fillColor=light-dark(#0C7B7D0D,#0C7B7D0D);fillStyle=auto;strokeColor=#00A4A6;verticalLabelPosition=top;verticalAlign=bottom;align=left;spacingTop=25;fontStyle=1;fontSize=12;fontColor=#00A4A6;fontFamily=Helvetica;container=0;" value="eu-west-2" vertex="1" parent="aws-cloud">
  <mxGeometry x="20" y="20" width="REGION_WIDTH" height="REGION_HEIGHT" as="geometry" />
</mxCell>
```

---

## Edges

Edge labels MUST be separate child cells — NOT inline `value` on the edge:

```xml
<!-- Edge -->
<mxCell id="edge-1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#0f62fe;strokeWidth=1.5;fontFamily=Helvetica;" edge="1" parent="1" source="SOURCE_ID" target="TARGET_ID">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
<!-- Edge label as separate child -->
<mxCell id="edge-1-label" value="HTTPS" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];labelBackgroundColor=none;fontFamily=Helvetica;fontSize=11;" connectable="0" vertex="1" parent="edge-1">
  <mxGeometry relative="1" x="-0.3" y="0" as="geometry">
    <mxPoint as="offset" />
  </mxGeometry>
</mxCell>
```

**ALWAYS set `labelBackgroundColor=none`** — never `#ffffff` (breaks dark mode).
Connect edges to service ICON cells, not to group containers.

---

## Step Badges (for diagrams with numbered flows)

On-diagram badge (28×28, teal `#007CBD`):
```xml
<mxCell id="step-1" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#007CBD;strokeColor=default;fontColor=#FFFFFF;fontStyle=1;fontSize=16;fontFamily=Helvetica;shadow=1;glass=0;strokeWidth=2;" value="1" vertex="1" parent="1">
  <mxGeometry x="BADGE_X" y="BADGE_Y" width="28" height="28" as="geometry" />
</mxCell>
```
Place near the source end of the corresponding edge, offset 20px above/left.
Add a right-sidebar legend panel for 7+ services (see xml-templates-structure reference).

---

## Auxiliary Services (CloudWatch, CloudTrail, X-Ray, IAM)

Place in a dashed unfilled rectangle labelled "Auxiliary Services" in a free corner inside the AWS Cloud group. No step numbers, no edges required:

```xml
<mxCell id="aux-group" style="rounded=0;fillColor=none;dashed=1;strokeColor=#666666;verticalAlign=top;fontStyle=1;fontSize=11;fontFamily=Helvetica;" value="Auxiliary Services" vertex="1" parent="aws-cloud">
  <mxGeometry x="X" y="Y" width="280" height="160" as="geometry" />
</mxCell>
```

---

## Common XML Errors to Avoid

- **Duplicate attributes:** `width="1150" width="1100"` — XML allows only one of each attribute per element. Always check `<mxGeometry>` tags have a single `width` and single `height`.
- **`light-dark()` in strokeColor:** Only valid in `fillColor` with `fillStyle=auto`. For `strokeColor` on actor containers, use a plain hex value like `#666666` — not `light-dark(...)`.
- **Double hyphens in comments:** `<!-- text -- more -->` is illegal XML. Use single hyphens or rephrase. Comments in this guide use single-word separators.
- **Icon as edge source/target when nested in container:** When an icon is a child of a container (`parent="container-id"`), edges that cross container boundaries must use `parent="1"` (the root), not the container's id — otherwise Draw.io cannot resolve the endpoint.

---

## Diagram Generation Checklist

Before writing the XML, verify:
- [ ] Every AWS service uses `mxgraph.aws4.resourceIcon` — ZERO generic rounded boxes
- [ ] Every icon is 48×48 inside a 120×120 category container
- [ ] Container `value` = category role, icon `value` = service name
- [ ] All edge labels are separate child `mxCell` elements with `connectable="0"`
- [ ] `labelBackgroundColor=none` on all edge labels
- [ ] Title block present with orange separator
- [ ] External actors in visible containers (not bare icons)
- [ ] Region/AWS Cloud group shapes wrap all AWS components
- [ ] `mxCell id="0"` and `id="1"` present at root
- [ ] NO inline HTML risk annotations (`<font color=...>`) in node labels
- [ ] For SA review diagrams only: use a separate annotation cell next to the node,
      NEVER embed HTML colour tags inside the node's `value` attribute

---

## SA Review Diagrams — Risk Annotation (Phase 2 only)

For the internal SA review diagram, annotate HIGH-risk components using a
separate floating text cell positioned NEXT TO the service container — not
inside the node label:

```xml
<!-- Risk annotation — separate floating cell, not part of the service node -->
<mxCell id="risk-orders-lambda" style="text;html=1;align=left;verticalAlign=top;whiteSpace=wrap;fontSize=9;fontColor=#cc0000;fontFamily=Helvetica;fontStyle=2;" value="⚠ HIGH: No provisioned concurrency" vertex="1" parent="1">
  <mxGeometry x="CONTAINER_X" y="CONTAINER_Y + 125" width="160" height="20" as="geometry" />
</mxCell>
```

Position the annotation directly below the container it refers to (y = container_y + 125).
Use `fontColor=#cc0000` and italic (`fontStyle=2`) — no background, no border.
