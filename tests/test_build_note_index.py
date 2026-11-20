"""Tests for tools/build_note_index.py against a small fake vault."""
import importlib.util
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def load(name, path):
    """Load a module from tools/ by path and register it under its own name.

    build_note_index.py does `from lint_notes import ...`, which relies on the
    script folder being on sys.path. Loading it by path in a test has no such
    path entry, so lint_notes is registered in sys.modules first.
    """
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lint = load("lint_notes", TOOLS / "lint_notes.py")
tool = load("build_note_index", TOOLS / "build_note_index.py")

TEMPLATE = """---
type: {type}
purpose: {purpose}
summary: {summary}
status: {status}
date: 2026-11-21
produced_by: [{produced_by}]
cites: [{cites}]
---

# {title}

body
"""


def write_note(root, rel, type="證據彙整", status="active", purpose="為什麼存在？",
               summary="結論。", cites=(), produced_by=()):
    """Write one note with valid frontmatter."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    text = TEMPLATE.format(
        type=type, purpose=purpose, summary=summary, status=status,
        cites=", ".join(f'"[[{c}]]"' for c in cites),
        produced_by=", ".join(f'"[[{p}]]"' for p in produced_by),
        title=Path(rel).stem,
    )
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_raw(root, rel, text):
    """Write a file verbatim."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def make_vault(root):
    """a cites b, b cites c, d is produced by c, old is superseded, v2ref points into v2_import."""
    write_note(root, "notes/a.md", cites=["b"])
    write_note(root, "notes/b.md", cites=["c"])
    write_note(root, "notes/c.md", type="索引")
    write_note(root, "notes/d.md", produced_by=["c"])
    write_note(root, "notes/orphan.md", type="規範")
    write_note(root, "notes/old.md", type="結果報告", status="superseded", cites=["b"])
    write_note(root, "notes/v2ref.md", type="索引", cites=["V2_NOTE"])
    write_note(root, "v2_import/docs/V2_NOTE.md")  # a real file, but not a note
    for rel in ("docs/CODEMAP.md", "docs/NOTE_INDEX.md"):
        write_raw(root, rel, "# generated, no frontmatter\n")
    return root


def parts(root):
    """Collect notes and edges from the fake vault."""
    notes = tool.collect_notes(root)
    internal, ext_v2, ext_other, broken = tool.collect_edges(notes, lint.Resolver(root))
    return notes, internal, ext_v2, ext_other, broken


def run(root, *extra):
    """Call the tool's main() with --root."""
    return tool.main(["--root", str(root), *extra])


@pytest.fixture()
def project(workdir):
    """The fake vault."""
    return make_vault(workdir)


# --------------------------------------------------------------------------- #
# what counts as a note
# --------------------------------------------------------------------------- #
def test_notes_exclude_v2_import_and_generated_files(project):
    assert sorted(tool.collect_notes(project)) == [
        "notes/a.md", "notes/b.md", "notes/c.md", "notes/d.md",
        "notes/old.md", "notes/orphan.md", "notes/v2ref.md",
    ]


def test_file_without_frontmatter_is_not_a_node(project):
    write_raw(project, "notes/plain.md", "# no frontmatter here\n")
    assert "notes/plain.md" not in tool.collect_notes(project)


# --------------------------------------------------------------------------- #
# upstream / downstream
# --------------------------------------------------------------------------- #
def test_upstream_cites(project):
    notes, internal, _v2, _other, _broken = parts(project)
    upstream, _down = tool.build_maps(notes, internal)
    assert upstream["notes/a.md"]["cites"] == ["notes/b.md"]
    assert upstream["notes/b.md"]["cites"] == ["notes/c.md"]
    assert upstream["notes/c.md"]["cites"] == []


def test_downstream_who_cites_it(project):
    notes, internal, _v2, _other, _broken = parts(project)
    _up, downstream = tool.build_maps(notes, internal)
    assert downstream["notes/b.md"]["cited_by"] == ["notes/a.md", "notes/old.md"]
    assert downstream["notes/c.md"]["cited_by"] == ["notes/b.md"]


def test_downstream_produced_by_is_reversed(project):
    notes, internal, _v2, _other, _broken = parts(project)
    upstream, downstream = tool.build_maps(notes, internal)
    assert upstream["notes/d.md"]["produced_by"] == ["notes/c.md"]
    assert downstream["notes/c.md"]["produces"] == ["notes/d.md"]


def test_isolated_nodes(project):
    notes, internal, external_v2, external_other, _broken = parts(project)
    assert tool.isolated_nodes(notes, internal, external_v2 + external_other) == [
        "notes/orphan.md"]


def test_note_linking_into_v2_import_is_not_isolated(project):
    notes, internal, external_v2, external_other, _broken = parts(project)
    assert "notes/v2ref.md" not in tool.isolated_nodes(
        notes, internal, external_v2 + external_other)


# --------------------------------------------------------------------------- #
# links that are not notes: v2_import is listed separately
# --------------------------------------------------------------------------- #
def test_edge_into_v2_import_is_listed_as_external_reference(project):
    _notes, internal, external_v2, _other, broken = parts(project)
    assert external_v2 == [("notes/v2ref.md", "cites", "v2_import/docs/V2_NOTE.md")]
    # it is not a node, so it is not an internal edge and not a broken link
    assert not any(dst.startswith("v2_import/") for _s, _f, dst in internal)
    assert broken == []


def test_external_reference_section_in_the_rendered_file(project):
    text = tool.render(project)
    section = text.split("## 外部參考（v2_import）")[1].split("\n## ")[0]
    assert "`notes/v2ref.md`" in section
    assert "`v2_import/docs/V2_NOTE.md`" in section
    # and the v2 copy never becomes a node of its own
    assert "### `v2_import/docs/V2_NOTE.md`" not in text


def test_ordinary_non_note_target_is_reported_separately(project):
    write_raw(project, "tools/some_script.py", "x = 1\n")
    write_note(project, "notes/produced.md", produced_by=["some_script.py"])
    _notes, _internal, _v2, external_other, _broken = parts(project)
    assert ("notes/produced.md", "produced_by", "tools/some_script.py") in external_other
    assert "## 其他非筆記目標" in tool.render(project)


def test_broken_link_is_reported(project):
    write_note(project, "notes/broken.md", cites=["nope"])
    _notes, _internal, _v2, _other, broken = parts(project)
    assert broken == [("notes/broken.md", "cites", "nope", None)]
    text = tool.render(project)
    assert "## 無法解析的連結" in text
    assert "[[nope]]" in text


def test_ambiguous_name_prefers_the_real_note_over_the_v2_copy(project):
    write_note(project, "docs/X.md")
    write_note(project, "v2_import/docs/X.md")
    write_note(project, "notes/linker.md", cites=["X"])
    _notes, internal, external_v2, _other, _broken = parts(project)
    assert ("notes/linker.md", "cites", "docs/X.md") in internal
    assert not any(src == "notes/linker.md" for src, _f, _d in external_v2)


# --------------------------------------------------------------------------- #
# grouping and the graph
# --------------------------------------------------------------------------- #
def test_grouped_by_type_in_canonical_order(project):
    text = tool.render(project)
    positions = [text.index(f"### {t}") for t in ("索引", "證據彙整", "結果報告", "規範")]
    assert positions == sorted(positions)


def test_mermaid_contains_active_notes_and_their_edges(project):
    text = tool.render(project)
    graph = text.split("```mermaid")[1].split("```")[0]
    assert "graph LR" in graph
    assert '"a"' in graph and '"b"' in graph
    assert '"old"' not in graph  # superseded notes are left out
    # a -> b, b -> c, d -> c (old -> b is excluded with old)
    assert graph.count("-->") == 3


def test_mermaid_is_omitted_above_sixty_active_nodes(workdir):
    for i in range(61):
        write_note(workdir, f"notes/n{i:02d}.md")
    text = tool.render(workdir)
    section = text.split("## 關係圖（status: active）")[1]
    assert "```mermaid" not in section
    assert "61" in section


def test_header_line_and_no_frontmatter(project):
    assert run(project) == 0
    first = (project / "docs" / "NOTE_INDEX.md").read_text(encoding="utf-8").split("\n")[0]
    assert first == "自動產生，請勿手動編輯；用 `python tools/build_note_index.py` 更新"
    assert not first.startswith("---")


# --------------------------------------------------------------------------- #
# --check and determinism
# --------------------------------------------------------------------------- #
def test_check_passes_when_fresh(project, capsys):
    assert run(project) == 0
    capsys.readouterr()
    assert run(project, "--check") == 0
    assert "[ok]" in capsys.readouterr().out


def test_check_detects_missing_output(workdir, capsys):
    # no docs/NOTE_INDEX.md at all (the vault fixture writes a placeholder, so use a bare dir)
    write_note(workdir, "notes/a.md")
    assert run(workdir, "--check") == 1
    assert "[missing]" in capsys.readouterr().out


def test_check_detects_stale_output(project, capsys):
    assert run(project) == 0
    write_note(project, "notes/added_later.md", cites=["b"])
    capsys.readouterr()
    assert run(project, "--check") == 1
    assert "[stale]" in capsys.readouterr().out


def test_render_is_deterministic(project):
    assert tool.render(project) == tool.render(project)


def test_written_file_is_byte_identical_across_runs(project):
    assert run(project) == 0
    first = (project / "docs" / "NOTE_INDEX.md").read_bytes()
    assert run(project) == 0
    second = (project / "docs" / "NOTE_INDEX.md").read_bytes()
    assert first == second
    assert not first.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in first
