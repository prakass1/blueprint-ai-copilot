"""
Blueprint AI MCP Server

Provides utility tools for the blueprint-ai Bob mode:
  - render_mermaid   : format a Mermaid diagram string for Bob chat rendering
  - export_drawio    : convert component/relationship JSON to Draw.io XML
  - write_drawio     : save Draw.io XML directly to the workspace as a .drawio file
  - save_mermaid     : save a Mermaid diagram string to the workspace as a .md file
  - write_doc        : safely write a markdown file into the open workspace
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("blueprint-ai")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MERMAID_KEYWORDS = (
    "graph ",
    "graph\n",
    "flowchart ",
    "flowchart\n",
    "sequenceDiagram",
    "classDiagram",
    "erDiagram",
    "stateDiagram",
    "gantt",
    "pie",
    "C4Context",
    "C4Container",
    "C4Component",
    "mindmap",
    "timeline",
)


# ---------------------------------------------------------------------------
# Tool: render_mermaid
# ---------------------------------------------------------------------------


@mcp.tool()
def render_mermaid(diagram_string: str) -> str:
    """
    Validate a Mermaid diagram string and return it formatted as a fenced
    code block so Bob can render it natively in chat.

    Args:
        diagram_string: Raw Mermaid diagram text (e.g. starting with 'graph TD').

    Returns:
        A triple-backtick mermaid fenced string on success, or an error message.
    """
    stripped = diagram_string.strip()
    if not stripped:
        return "ERROR: diagram_string is empty."

    if not any(stripped.startswith(kw) for kw in MERMAID_KEYWORDS):
        supported = ", ".join(
            kw.strip() for kw in MERMAID_KEYWORDS if kw.strip()
        )
        return (
            f"ERROR: diagram_string does not start with a recognised Mermaid keyword. "
            f"Supported: {supported}."
        )

    return f"```mermaid\n{stripped}\n```"


# ---------------------------------------------------------------------------
# Tool: export_drawio
# ---------------------------------------------------------------------------


@mcp.tool()
def export_drawio(xml_content: str) -> str:
    """
    Validate and return a Draw.io XML string ready to be saved via write_drawio.

    The caller (Blueprint AI) is responsible for generating the full AWS4-compliant
    XML using the style rules in .bob/instructions/drawio-style-guide.md.
    This tool validates the XML is well-formed and returns it for saving.

    Args:
        xml_content: Full Draw.io XML string. Must start with <?xml or <mxfile.

    Returns:
        The validated XML string on success, or an error message.
    """
    stripped = xml_content.strip()
    if not stripped:
        return "ERROR: xml_content is empty."
    if not (stripped.startswith("<?xml") or stripped.startswith("<mxfile")):
        return "ERROR: xml_content must start with <?xml or <mxfile."
    # Basic well-formedness checks
    required = ["<mxfile", "<diagram", "<mxGraphModel", "<root>", 'id="0"', 'id="1"']
    missing = [tag for tag in required if tag not in stripped]
    if missing:
        return f"ERROR: XML is missing required elements: {', '.join(missing)}"
    if "rounded=1;whiteSpace=wrap" in stripped and "mxgraph.aws4" not in stripped:
        return (
            "ERROR: Diagram uses generic rounded boxes instead of AWS4 icons. "
            "Read .bob/instructions/drawio-style-guide.md and regenerate using "
            "mxgraph.aws4.resourceIcon shapes."
        )
    return stripped


# ---------------------------------------------------------------------------
# Tool: write_drawio
# ---------------------------------------------------------------------------


@mcp.tool()
def write_drawio(relative_path: str, xml_content: str) -> str:
    """
    Save a Draw.io XML diagram directly into the workspace as a .drawio file.
    Automatically called after the user confirms the diagram — no manual copy-paste needed.

    Args:
        relative_path: Path relative to workspace root (e.g. 'docs/architecture.drawio').
                       Must end in .drawio or .xml. Must not contain '..' or be absolute.
        xml_content:   Full Draw.io XML string (must start with <?xml or <mxfile).

    Returns:
        Confirmation message on success, or an error message.
    """
    if os.path.isabs(relative_path):
        return "ERROR: relative_path must not be an absolute path."

    parts = Path(relative_path).parts
    if ".." in parts:
        return "ERROR: relative_path must not contain '..' segments."

    if not (relative_path.endswith(".drawio") or relative_path.endswith(".xml")):
        return "ERROR: relative_path must end in .drawio or .xml."

    stripped = xml_content.strip()
    if not (stripped.startswith("<?xml") or stripped.startswith("<mxfile")):
        return "ERROR: xml_content does not appear to be valid Draw.io XML."

    workspace_root = os.environ.get("WORKSPACE_ROOT") or os.getcwd()
    target = Path(workspace_root) / relative_path

    try:
        target.resolve().relative_to(Path(workspace_root).resolve())
    except ValueError:
        return "ERROR: Resolved path escapes the workspace root."

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(xml_content, encoding="utf-8")
    return f"Draw.io diagram saved to {relative_path}"


# ---------------------------------------------------------------------------
# Tool: save_mermaid
# ---------------------------------------------------------------------------


@mcp.tool()
def save_mermaid(relative_path: str, diagram_string: str) -> str:
    """
    Save a Mermaid diagram into the workspace as a markdown file with a fenced
    mermaid code block. Bob renders this natively when the file is opened.

    Args:
        relative_path: Path relative to workspace root (e.g. 'docs/architecture-diagram.md').
                       Must not contain '..' or be absolute.
        diagram_string: Raw Mermaid diagram text (e.g. starting with 'graph TD').

    Returns:
        Confirmation message on success, or an error message.
    """
    if os.path.isabs(relative_path):
        return "ERROR: relative_path must not be an absolute path."

    parts = Path(relative_path).parts
    if ".." in parts:
        return "ERROR: relative_path must not contain '..' segments."

    stripped = diagram_string.strip()
    if not stripped:
        return "ERROR: diagram_string is empty."

    if not any(stripped.startswith(kw) for kw in MERMAID_KEYWORDS):
        return "ERROR: diagram_string does not start with a recognised Mermaid keyword."

    workspace_root = os.environ.get("WORKSPACE_ROOT") or os.getcwd()
    target = Path(workspace_root) / relative_path

    try:
        target.resolve().relative_to(Path(workspace_root).resolve())
    except ValueError:
        return "ERROR: Resolved path escapes the workspace root."

    target.parent.mkdir(parents=True, exist_ok=True)
    content = f"# Architecture Diagram\n\n```mermaid\n{stripped}\n```\n"
    target.write_text(content, encoding="utf-8")
    return f"Mermaid diagram saved to {relative_path}"


def _xml_escape(text: str) -> str:
    """Escape characters that are unsafe inside XML attribute values."""
    return (
        text.replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


# ---------------------------------------------------------------------------
# Tool: write_doc
# ---------------------------------------------------------------------------


@mcp.tool()
def write_doc(relative_path: str, content: str) -> str:
    """
    Write a markdown documentation file into the open workspace.

    Args:
        relative_path: Path relative to the workspace root (e.g. 'docs/architecture.md').
                       Must not contain '..' segments or be an absolute path.
        content:       Full markdown content to write.

    Returns:
        Confirmation message on success, or an error message.
    """
    # Security: reject absolute paths
    if os.path.isabs(relative_path):
        return "ERROR: relative_path must not be an absolute path."

    # Security: reject path traversal
    parts = Path(relative_path).parts
    if ".." in parts:
        return "ERROR: relative_path must not contain '..' segments."

    workspace_root = os.environ.get("WORKSPACE_ROOT") or os.getcwd()
    target = Path(workspace_root) / relative_path

    # Ensure the resolved path is still inside the workspace root
    try:
        target.resolve().relative_to(Path(workspace_root).resolve())
    except ValueError:
        return "ERROR: Resolved path escapes the workspace root."

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Written to {relative_path}"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
