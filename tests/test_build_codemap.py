"""Tests for tools/build_codemap.py against a small fake project built in the repo's scratch dir."""
import importlib.util
from pathlib import Path

import pytest

TOOL_PATH = Path(__file__).resolve().parents[1] / "tools" / "build_codemap.py"


def load_tool():
    """Load tools/build_codemap.py by path, without touching sys.path."""
    spec = importlib.util.spec_from_file_location("build_codemap", TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tool = load_tool()

INIT = '''"""Demo package."""


def alpha(x, y=2):
    """Alpha does a thing."""
    return x + y


def _hidden():
    pass


def no_doc(a, *args, **kw):
    return None
'''

UTIL = '''"""Utilities."""
from demo import alpha

import demo


class Box:
    """A box."""

    def open(self, key):
        """Open it."""
        return key

    def _close(self):
        pass


def kwonly(a, *, c=3):
    """Kw-only."""
    return a
'''

RUN = '''"""Runner."""
from demo.util import Box


def go(box):
    """Go."""
    return box
'''


def line_of(text, needle):
    """1-based line number of the line that starts with needle."""
    for i, line in enumerate(text.split("\n"), start=1):
        if line.startswith(needle):
            return i
    raise AssertionError(f"needle not found: {needle!r}")


def make_project(root):
    """Write the fake project and return its root."""
    (root / "src" / "demo").mkdir(parents=True)
    (root / "tools").mkdir()
    for path, text in [
        (root / "src" / "demo" / "__init__.py", INIT),
        (root / "src" / "demo" / "util.py", UTIL),
        (root / "tools" / "run.py", RUN),
    ]:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return root


def write_py(path, text):
    """Write a Python source file with LF newlines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def infos_for(root):
    """Analyse the fake project and return {path: info}."""
    files = tool.iter_py_files(root)
    index = tool.build_index(files)
    return {i["path"]: i for i in tool.analyse(root, files, index)}


def run(root, *extra):
    """Call the tool's main() with --root."""
    return tool.main(["--root", str(root), *extra])


@pytest.fixture()
def project(workdir):
    """The fake project, built in the repo's writable scratch dir (see conftest)."""
    return make_project(workdir)


# --------------------------------------------------------------------------- #
# symbols, signatures, line numbers
# --------------------------------------------------------------------------- #
def test_functions_and_line_numbers(project):
    info = infos_for(project)["src/demo/__init__.py"]
    names = [(s["kind"], s["name"], s["line"]) for s in info["symbols"]]
    assert names == [
        ("function", "alpha", line_of(INIT, "def alpha(")),
        ("function", "_hidden", line_of(INIT, "def _hidden(")),
        ("function", "no_doc", line_of(INIT, "def no_doc(")),
    ]


def test_class_and_methods_listed_with_lines(project):
    info = infos_for(project)["src/demo/util.py"]
    got = [(s["kind"], s["name"], s["line"]) for s in info["symbols"]]
    assert got == [
        ("class", "Box", line_of(UTIL, "class Box:")),
        ("method", "open", line_of(UTIL, "    def open(")),
        ("method", "_close", line_of(UTIL, "    def _close(")),
        ("function", "kwonly", line_of(UTIL, "def kwonly(")),
    ]


def test_signatures(project):
    info = infos_for(project)["src/demo/__init__.py"]
    sigs = {s["name"]: s["sig"] for s in info["symbols"]}
    assert sigs["alpha"] == "(x, y=2)"
    assert sigs["no_doc"] == "(a, *args, **kw)"
    util = {s["name"]: s["sig"] for s in infos_for(project)["src/demo/util.py"]["symbols"]}
    assert util["kwonly"] == "(a, *, c=3)"
    assert util["open"] == "(self, key)"


def test_docstring_first_line_and_missing(project):
    info = infos_for(project)["src/demo/__init__.py"]
    docs = {s["name"]: s["doc"] for s in info["symbols"]}
    assert docs["alpha"] == "Alpha does a thing."
    assert docs["no_doc"] is None
    assert info["doc"] == "Demo package."


def test_line_count(project):
    info = infos_for(project)["src/demo/__init__.py"]
    assert info["lines"] == len(INIT.rstrip("\n").split("\n"))


# --------------------------------------------------------------------------- #
# imports and the reverse index
# --------------------------------------------------------------------------- #
def test_internal_imports_resolved_to_paths(project):
    info = infos_for(project)
    assert info["src/demo/util.py"]["resolved"] == ["src/demo/__init__.py"]
    assert info["tools/run.py"]["resolved"] == ["src/demo/util.py"]
    assert info["src/demo/__init__.py"]["resolved"] == []


def test_stdlib_imports_are_not_listed(project):
    info = infos_for(project)["src/demo/util.py"]
    assert "pathlib" not in info["resolved"]


def test_reverse_index(project):
    files = tool.iter_py_files(project)
    index = tool.build_index(files)
    rev = tool.reverse_index(tool.analyse(project, files, index))
    assert rev["src/demo/__init__.py"] == ["src/demo/util.py"]
    assert rev["src/demo/util.py"] == ["tools/run.py"]
    assert rev["tools/run.py"] == []


def test_relative_import_resolves(project):
    path = project / "src" / "demo" / "rel.py"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Relative."""\nfrom . import util\n\n\ndef f():\n    """F."""\n')
    assert infos_for(project)["src/demo/rel.py"]["resolved"] == ["src/demo/util.py"]


def test_from_import_with_several_names_records_every_submodule(project):
    write_py(project / "src" / "demo" / "helpers.py", '"""Helpers."""\n')
    write_py(project / "src" / "demo" / "multi.py",
             '"""Multi."""\nfrom . import helpers, util\n')
    assert infos_for(project)["src/demo/multi.py"]["resolved"] == [
        "src/demo/helpers.py",
        "src/demo/util.py",
    ]


def test_relative_import_two_levels_up(project):
    write_py(project / "src" / "demo" / "sub" / "__init__.py", '"""Sub package."""\n')
    write_py(project / "src" / "demo" / "sub" / "mod.py",
             '"""Mod."""\nfrom .. import util\n')
    assert infos_for(project)["src/demo/sub/mod.py"]["resolved"] == ["src/demo/util.py"]


def test_from_import_of_a_plain_name_falls_back_to_the_package(project):
    write_py(project / "src" / "demo" / "caller.py",
             '"""Caller."""\nfrom demo import some_function\n')
    assert infos_for(project)["src/demo/caller.py"]["resolved"] == ["src/demo/__init__.py"]


def test_import_as_alias_is_resolved(project):
    write_py(project / "src" / "demo" / "alias_user.py",
             '"""Alias."""\nimport demo.util as u\n')
    assert infos_for(project)["src/demo/alias_user.py"]["resolved"] == ["src/demo/util.py"]


# --------------------------------------------------------------------------- #
# warnings
# --------------------------------------------------------------------------- #
def test_bom_file_is_parsed_and_warned(project):
    path = project / "src" / "demo" / "bom.py"
    path.write_bytes(b'\xef\xbb\xbf"""Has BOM."""\n\n\ndef f():\n    """F."""\n')
    info = infos_for(project)["src/demo/bom.py"]
    assert info["bom"] is True
    assert [s["name"] for s in info["symbols"]] == ["f"]
    text = tool.render(project)
    bom_section = text.split("### 帶 BOM 的檔案")[1].split("###")[0]
    assert "src/demo/bom.py" in bom_section


def test_large_file_warning(project):
    path = project / "tools" / "big.py"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Big."""\n')
        for i in range(510):
            f.write(f"X{i} = {i}\n")
    text = tool.render(project)
    section = text.split("### 超過 500 行的檔案")[1].split("###")[0]
    assert "tools/big.py" in section


def test_undocumented_public_function_count(project):
    files = tool.iter_py_files(project)
    index = tool.build_index(files)
    counts = {i["path"]: tool.undoc_public(i) for i in tool.analyse(project, files, index)}
    # alpha and kwonly have docstrings, _hidden is private, no_doc is public and bare
    assert counts["src/demo/__init__.py"] == 1


def test_test_files_are_not_counted_as_undocumented(project):
    write_py(project / "tests" / "test_demo.py", "def test_bare():\n    assert True\n")
    files = tool.iter_py_files(project)
    index = tool.build_index(files)
    counts = {i["path"]: tool.undoc_public(i) for i in tool.analyse(project, files, index)}
    assert counts["tests/test_demo.py"] == 0


def test_excluded_dirs_are_not_scanned(project):
    # excluded names must be ignored even when they sit inside a scanned dir
    for dirname in ("src/demo/v2_import", "src/data", "tools/.tmp", "v2_import", ".tmp"):
        d = project / dirname
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "x.py", "w", encoding="utf-8", newline="\n") as f:
            f.write('"""nope."""\n')
    scanned = [p.as_posix() for p in tool.iter_py_files(project)]
    assert scanned == ["src/demo/__init__.py", "src/demo/util.py", "tools/run.py"]


# --------------------------------------------------------------------------- #
# output and --check
# --------------------------------------------------------------------------- #
def test_output_starts_with_the_generated_at_notice(project):
    assert run(project) == 0
    first = (project / "docs" / "CODEMAP.md").read_text(encoding="utf-8").split("\n")[0]
    assert first == "自動產生，請勿手動編輯；用 `python tools/build_codemap.py` 更新"
    assert not first.startswith("---")


def test_check_passes_when_fresh(project, capsys):
    assert run(project) == 0
    capsys.readouterr()
    assert run(project, "--check") == 0
    assert "[ok]" in capsys.readouterr().out


def test_check_detects_missing_output(project, capsys):
    assert run(project, "--check") == 1
    assert "[missing]" in capsys.readouterr().out


def test_check_detects_stale_output(project, capsys):
    assert run(project) == 0
    path = project / "src" / "demo" / "__init__.py"
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n\ndef added_later():\n    \"\"\"New.\"\"\"\n")
    capsys.readouterr()
    assert run(project, "--check") == 1
    assert "[stale]" in capsys.readouterr().out


def test_check_detects_sys_path_insert(project, capsys):
    assert run(project) == 0
    path = project / "tools" / "hack.py"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Hack."""\nimport sys\n\nsys.path.insert(0, "elsewhere")\n')
    capsys.readouterr()
    assert run(project, "--check") == 1
    out = capsys.readouterr().out
    assert "sys.path.insert" in out
    assert "tools/hack.py:4" in out


def test_check_detects_v2_import(project, capsys):
    assert run(project) == 0
    path = project / "src" / "demo" / "bad.py"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Bad."""\nfrom v2_import.core import engine\n')
    capsys.readouterr()
    assert run(project, "--check") == 1
    out = capsys.readouterr().out
    assert "v2_import" in out
    assert "src/demo/bad.py:2" in out


def test_violations_are_in_the_warnings_section(project):
    with open(project / "tools" / "hack.py", "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Hack."""\nimport sys\n\nsys.path.insert(0, "x")\n')
    text = tool.render(project)
    section = text.split("### 使用 `sys.path.insert`")[1].split("###")[0]
    assert "`tools/hack.py:4`" in section


# --------------------------------------------------------------------------- #
# determinism
# --------------------------------------------------------------------------- #
def test_render_is_deterministic(project):
    assert tool.render(project) == tool.render(project)
    files = tool.iter_py_files(project)
    index = tool.build_index(files)
    infos = tool.analyse(project, files, index)
    assert tool.render(project, infos) == tool.render(project, infos)


def test_written_file_is_byte_identical_across_runs(project):
    assert run(project) == 0
    first = (project / "docs" / "CODEMAP.md").read_bytes()
    assert run(project) == 0
    second = (project / "docs" / "CODEMAP.md").read_bytes()
    assert first == second
    assert not first.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in first
