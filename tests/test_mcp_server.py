"""
Unit tests for the Blueprint AI MCP server tools.
Tests are written against the tool functions directly (no MCP transport needed).
"""

import json
from pathlib import Path

# Import the tool functions directly
from src.mcp_server.server import (
    export_drawio,
    render_mermaid,
    save_mermaid,
    write_doc,
    write_drawio,
)

# ---------------------------------------------------------------------------
# render_mermaid
# ---------------------------------------------------------------------------


class TestRenderMermaid:
    def test_graph_td_returns_fenced_block(self):
        diagram = "graph TD\n    A --> B"
        result = render_mermaid(diagram)
        assert result.startswith("```mermaid")
        assert result.endswith("```")
        assert "graph TD" in result

    def test_flowchart_accepted(self):
        result = render_mermaid("flowchart LR\n    A --> B")
        assert "```mermaid" in result

    def test_sequence_diagram_accepted(self):
        result = render_mermaid("sequenceDiagram\n    Alice->>Bob: Hello")
        assert "```mermaid" in result

    def test_c4_context_accepted(self):
        result = render_mermaid("C4Context\n    Person(user, 'User')")
        assert "```mermaid" in result

    def test_empty_string_returns_error(self):
        result = render_mermaid("")
        assert result.startswith("ERROR")

    def test_whitespace_only_returns_error(self):
        result = render_mermaid("   \n  ")
        assert result.startswith("ERROR")

    def test_unknown_keyword_returns_error(self):
        result = render_mermaid("SELECT * FROM users")
        assert result.startswith("ERROR")
        assert "Mermaid" in result

    def test_leading_whitespace_is_stripped_before_validation(self):
        result = render_mermaid("  graph TD\n    A --> B")
        assert "```mermaid" in result


# ---------------------------------------------------------------------------
# export_drawio
# ---------------------------------------------------------------------------


class TestExportDrawio:
    def _valid_payload(self):
        return json.dumps(
            {
                "components": [
                    {"id": "1", "label": "API Gateway", "type": "service"},
                    {"id": "2", "label": "Lambda", "type": "compute"},
                    {"id": "3", "label": "S3 Bucket", "type": "storage"},
                ],
                "relationships": [
                    {"from": "1", "to": "2", "label": "invokes"},
                    {"from": "2", "to": "3", "label": "reads/writes"},
                ],
            }
        )

    def test_returns_valid_xml(self):
        result = export_drawio(self._valid_payload())
        assert result.startswith('<?xml version="1.0"')
        assert "<mxfile>" in result
        assert "</mxfile>" in result

    def test_component_labels_present(self):
        result = export_drawio(self._valid_payload())
        assert "API Gateway" in result
        assert "Lambda" in result
        assert "S3 Bucket" in result

    def test_relationship_labels_present(self):
        result = export_drawio(self._valid_payload())
        assert "invokes" in result
        assert "reads/writes" in result

    def test_empty_components_and_relationships(self):
        payload = json.dumps({"components": [], "relationships": []})
        result = export_drawio(payload)
        assert "<mxfile>" in result

    def test_invalid_json_returns_error(self):
        result = export_drawio("not json at all")
        assert result.startswith("ERROR")

    def test_wrong_types_returns_error(self):
        result = export_drawio(json.dumps({"components": "not a list", "relationships": []}))
        assert result.startswith("ERROR")

    def test_xml_escaping(self):
        payload = json.dumps(
            {
                "components": [{"id": "1", "label": 'A & B "quoted" <tag>'}],
                "relationships": [],
            }
        )
        result = export_drawio(payload)
        assert "&amp;" in result
        assert "&quot;" in result
        assert "&lt;" in result
        assert "&gt;" in result
        # Raw dangerous chars must not appear inside attribute values
        assert 'value="A & B' not in result


# ---------------------------------------------------------------------------
# write_doc
# ---------------------------------------------------------------------------


class TestWriteDoc:
    def test_writes_file_to_workspace(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_doc("docs/architecture.md", "# Architecture\n\nHello.")
        assert result == "Written to docs/architecture.md"
        written = (tmp_path / "docs" / "architecture.md").read_text()
        assert "# Architecture" in written

    def test_creates_parent_directories(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        write_doc("a/b/c/deep.md", "content")
        assert (tmp_path / "a" / "b" / "c" / "deep.md").exists()

    def test_rejects_absolute_path(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_doc("/etc/passwd", "evil")
        assert result.startswith("ERROR")
        assert not Path("/etc/passwd_test").exists()

    def test_rejects_path_traversal_dotdot(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_doc("../outside.md", "evil")
        assert result.startswith("ERROR")
        msg = result.lower()
        assert "'..'".lower() in msg or "traversal" in msg or "escape" in msg

    def test_rejects_nested_path_traversal(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_doc("docs/../../outside.md", "evil")
        assert result.startswith("ERROR")

    def test_defaults_to_cwd_when_workspace_root_unset(self, tmp_path, monkeypatch):
        monkeypatch.delenv("WORKSPACE_ROOT", raising=False)
        monkeypatch.chdir(tmp_path)
        result = write_doc("test_output.md", "# Test")
        assert result == "Written to test_output.md"
        assert (tmp_path / "test_output.md").exists()


# ---------------------------------------------------------------------------
# write_drawio
# ---------------------------------------------------------------------------


VALID_DRAWIO_XML = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    "<mxfile>\n"
    '  <diagram name="Test"><mxGraphModel><root>'
    '<mxCell id="0"/><mxCell id="1" parent="0"/>'
    "</root></mxGraphModel></diagram>\n"
    "</mxfile>"
)


class TestWriteDrawio:
    def test_writes_drawio_file(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("docs/architecture.drawio", VALID_DRAWIO_XML)
        assert result == "Draw.io diagram saved to docs/architecture.drawio"
        assert (tmp_path / "docs" / "architecture.drawio").exists()

    def test_creates_parent_directories(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        write_drawio("a/b/architecture.drawio", VALID_DRAWIO_XML)
        assert (tmp_path / "a" / "b" / "architecture.drawio").exists()

    def test_accepts_xml_extension(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("docs/arch.xml", VALID_DRAWIO_XML)
        assert "saved to" in result

    def test_rejects_non_drawio_extension(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("docs/architecture.png", VALID_DRAWIO_XML)
        assert result.startswith("ERROR")

    def test_rejects_invalid_xml_content(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("docs/architecture.drawio", "not xml at all")
        assert result.startswith("ERROR")

    def test_rejects_absolute_path(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("/etc/evil.drawio", VALID_DRAWIO_XML)
        assert result.startswith("ERROR")

    def test_rejects_path_traversal(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = write_drawio("../evil.drawio", VALID_DRAWIO_XML)
        assert result.startswith("ERROR")

    def test_mxfile_start_also_valid(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        mxfile_xml = "<mxfile><diagram name='Test'></diagram></mxfile>"
        result = write_drawio("docs/arch.drawio", mxfile_xml)
        assert "saved to" in result


# ---------------------------------------------------------------------------
# save_mermaid
# ---------------------------------------------------------------------------


class TestSaveMermaid:
    def test_writes_markdown_file_with_fenced_block(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = save_mermaid("docs/architecture-diagram.md", "graph TD\n    A --> B")
        assert result == "Mermaid diagram saved to docs/architecture-diagram.md"
        content = (tmp_path / "docs" / "architecture-diagram.md").read_text()
        assert "```mermaid" in content
        assert "graph TD" in content

    def test_creates_parent_directories(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        save_mermaid("deep/nested/diagram.md", "graph TD\n    A --> B")
        assert (tmp_path / "deep" / "nested" / "diagram.md").exists()

    def test_rejects_empty_diagram(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = save_mermaid("docs/diagram.md", "")
        assert result.startswith("ERROR")

    def test_rejects_invalid_mermaid_keyword(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = save_mermaid("docs/diagram.md", "not a mermaid diagram")
        assert result.startswith("ERROR")

    def test_rejects_absolute_path(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = save_mermaid("/etc/evil.md", "graph TD\n    A --> B")
        assert result.startswith("ERROR")

    def test_rejects_path_traversal(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        result = save_mermaid("../evil.md", "graph TD\n    A --> B")
        assert result.startswith("ERROR")

    def test_file_contains_heading(self, tmp_path, monkeypatch):
        monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
        save_mermaid("docs/diagram.md", "graph TD\n    A --> B")
        content = (tmp_path / "docs" / "diagram.md").read_text()
        assert "# Architecture Diagram" in content
