"""Build docs/CODEMAP.md: where every function lives, what it does, and who uses it.

Usage:
    python tools/build_codemap.py              # regenerate docs/CODEMAP.md
    python tools/build_codemap.py --check      # do not write; exit non-zero if stale
                                               # or if a hard rule is violated

Scans src/, tests/, tools/, experiments/; never v2_import/, .tmp/, data/.
Reads every file as utf-8-sig so a BOM cannot break parsing.

Output is deterministic: everything is sorted and no timestamp is written, so the
same tree always produces byte-identical output. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

SCAN_DIRS = ("src", "tests", "tools", "experiments")
EXCLUDE_PARTS = {"v2_import", ".tmp", "data", "__pycache__"}
BIG_FILE_LINES = 500
NO_DOC = "（無說明）"
HEADER = "自動產生，請勿手動編輯；用 `python tools/build_codemap.py` 更新"
DEFAULT_OUT = Path("docs") / "CODEMAP.md"


# --------------------------------------------------------------------------- #
# discovery and parsing
# --------------------------------------------------------------------------- #
def iter_py_files(root: Path) -> list[Path]:
    """Every .py under the scanned dirs, as root-relative paths, sorted."""
    found = []
    for name in SCAN_DIRS:
        base = root / name
        if not base.is_dir():
            continue
        for path in base.rglob("*.py"):
            rel = path.relative_to(root)
            if any(part in EXCLUDE_PARTS or part.startswith(".") for part in rel.parts[:-1]):
                continue
            found.append(rel)
    return sorted(found, key=lambda p: p.as_posix())


def module_names(rel: Path) -> list[str]:
    """Dotted names this file can be imported as (src/ layout plus top-level script)."""
    posix = rel.as_posix()
    names = []
    for prefix in ("src/", ""):
        if not posix.startswith(prefix):
            continue
        parts = posix[len(prefix):-3].split("/")
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        if parts:
            names.append(".".join(parts))
    if rel.stem != "__init__":
        names.append(rel.stem)
    seen, out = set(), []
    for n in names:
        if n and n not in seen:
            seen.add(n)
            out.append(n)
    return out


def first_line(doc: str | None) -> str | None:
    """First line of a docstring, or None if there is none."""
    if not doc:
        return None
    line = doc.strip().splitlines()[0].strip() if doc.strip() else ""
    return line or None


def signature(node: ast.AST) -> str:
    """Reconstruct the parameter signature, e.g. (a, b=1, *args, c, **kw)."""
    a = node.args
    parts: list[str] = []

    posonly = list(getattr(a, "posonlyargs", []))
    positional = posonly + list(a.args)
    defaults: list = list(a.defaults)
    padded = [None] * (len(positional) - len(defaults)) + defaults
    for i, (arg, default) in enumerate(zip(positional, padded)):
        text = arg.arg
        if default is not None:
            text += "=" + ast.unparse(default)
        parts.append(text)
    if posonly:
        parts.insert(len(posonly), "/") if len(posonly) < len(positional) else parts.append("/")

    if a.vararg is not None:
        parts.append("*" + a.vararg.arg)
    elif a.kwonlyargs:
        parts.append("*")
    for arg, default in zip(a.kwonlyargs, a.kw_defaults):
        text = arg.arg
        if default is not None:
            text += "=" + ast.unparse(default)
        parts.append(text)
    if a.kwarg is not None:
        parts.append("**" + a.kwarg.arg)
    return "(" + ", ".join(parts) + ")"


def symbols_of(tree: ast.Module) -> list[dict]:
    """Top-level classes and functions, plus each class's methods."""
    out = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append({
                "kind": "function", "name": node.name, "line": node.lineno,
                "sig": signature(node), "doc": first_line(ast.get_docstring(node)),
            })
        elif isinstance(node, ast.ClassDef):
            out.append({
                "kind": "class", "name": node.name, "line": node.lineno,
                "sig": None, "doc": first_line(ast.get_docstring(node)),
            })
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append({
                        "kind": "method", "name": sub.name, "line": sub.lineno,
                        "sig": signature(sub), "doc": first_line(ast.get_docstring(sub)),
                    })
    return out


def imports_of(tree: ast.Module) -> list[dict]:
    """Every import statement, with its line, as written."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                out.append({"name": alias.name, "level": 0, "line": node.lineno, "alias": None})
        elif isinstance(node, ast.ImportFrom):
            out.append({
                "name": node.module or "", "level": node.level or 0,
                "line": node.lineno, "alias": None,
                "aliases": [al.name for al in node.names],
            })
    return sorted(out, key=lambda d: (d["line"], d["name"]))


def is_sys_path_insert(node: ast.AST) -> bool:
    """Match the exact sys.path.insert(...) call shape."""
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if not isinstance(func, ast.Attribute) or func.attr != "insert":
        return False
    inner = func.value
    return (isinstance(inner, ast.Attribute) and inner.attr == "path"
            and isinstance(inner.value, ast.Name) and inner.value.id == "sys")


def is_v2_import(node: ast.AST) -> bool:
    """True if this import node pulls in v2_import (a hard-rule violation)."""
    if isinstance(node, ast.Import):
        return any(al.name.split(".")[0] == "v2_import" for al in node.names)
    if isinstance(node, ast.ImportFrom):
        return (node.level or 0) == 0 and (node.module or "").split(".")[0] == "v2_import"
    return False


# --------------------------------------------------------------------------- #
# import resolution
# --------------------------------------------------------------------------- #
def build_index(files: list[Path]) -> dict[str, Path]:
    """Dotted module name -> file. First file wins, in sorted order (deterministic)."""
    index: dict[str, Path] = {}
    for rel in files:
        for name in module_names(rel):
            index.setdefault(name, rel)
    return index


def resolve(name: str, index: dict[str, Path]) -> Path | None:
    """Resolve an absolute module name, allowing truncation to a parent package."""
    if not name:
        return None
    if name in index:
        return index[name]
    parts = name.split(".")
    for i in range(len(parts) - 1, 0, -1):
        candidate = ".".join(parts[:i])
        if candidate in index:
            return index[candidate]
    return None


def ascend(package: str, level: int) -> str:
    """Base package for a relative import: drop (level - 1) trailing components."""
    if level <= 1 or not package:
        return package
    parts = package.split(".")
    drop = level - 1
    return ".".join(parts[:-drop]) if drop < len(parts) else ""


def resolve_from(base: str, aliases: list[str], index: dict[str, Path]) -> list[Path]:
    """Resolve every target of a `from base import a, b` import.

    `from demo import util` can name either a submodule or a symbol defined in
    demo/__init__.py. A submodule is the real dependency, so `base.<name>` is
    tried first; the base module itself is used only when no name resolves.
    """
    hits: list[Path] = []
    for alias in aliases:
        hit = resolve(f"{base}.{alias}", index)
        if hit is not None and hit not in hits:
            hits.append(hit)
    if not hits:
        hit = resolve(base, index)
        if hit is not None:
            hits.append(hit)
    return hits


# --------------------------------------------------------------------------- #
# analysis
# --------------------------------------------------------------------------- #
def analyse(root: Path, files: list[Path], index: dict[str, Path]) -> list[dict]:
    """Read and parse one file's worth of facts: symbols, imports, violations."""
    results = []
    for rel in files:
        raw = (root / rel).read_bytes()
        has_bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig", errors="replace")
        info = {
            "path": rel.as_posix(),
            "rel": rel,
            "lines": len(text.splitlines()),
            "bom": has_bom,
            "doc": None,
            "symbols": [],
            "imports": [],
            "resolved": [],
            "parse_error": None,
            "sys_path": [],
            "v2": [],
        }
        try:
            tree = ast.parse(text, filename=rel.as_posix())
        except SyntaxError as exc:
            info["parse_error"] = f"{exc.msg}（第 {exc.lineno} 行）"
            results.append(info)
            continue

        info["doc"] = first_line(ast.get_docstring(tree))
        info["symbols"] = symbols_of(tree)
        info["imports"] = imports_of(tree)

        package = module_names(rel)[0]
        if rel.name != "__init__.py" and "." in package:
            package = package.rpartition(".")[0]

        targets = []
        for imp in info["imports"]:
            if imp["level"]:
                base = ascend(package, imp["level"])
                if imp["name"]:
                    base = f"{base}.{imp['name']}" if base else imp["name"]
                found = resolve_from(base, imp.get("aliases") or [], index)
            elif imp.get("aliases") is not None:
                found = resolve_from(imp["name"], imp["aliases"], index)
            else:
                hit = resolve(imp["name"], index)
                found = [hit] if hit is not None else []
            targets.extend(t for t in found if t != rel)
        info["resolved"] = sorted({t.as_posix() for t in targets})

        for node in ast.walk(tree):
            if is_sys_path_insert(node):
                info["sys_path"].append(node.lineno)
            if is_v2_import(node):
                info["v2"].append(node.lineno)
        info["sys_path"].sort()
        info["v2"].sort()
        results.append(info)
    return results


def reverse_index(infos: list[dict]) -> dict[str, list[str]]:
    """Map each file to the sorted list of files that import it."""
    rev: dict[str, list[str]] = {info["path"]: [] for info in infos}
    for info in infos:
        for target in info["resolved"]:
            if target in rev:
                rev[target].append(info["path"])
    return {k: sorted(set(v)) for k, v in rev.items()}


def undoc_public(info: dict) -> int:
    """Count public functions and methods that have no docstring.

    Files under tests/ are not counted: test functions are named for what they
    check and rarely carry docstrings, so counting them only adds noise.
    """
    if info["path"].startswith("tests/"):
        return 0
    return sum(1 for s in info["symbols"]
               if s["kind"] in ("function", "method")
               and not s["name"].startswith("_")
               and s["doc"] is None)


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _cell(text: str) -> str:
    """Make a value safe inside a Markdown table cell.

    Docstrings sometimes quote a wikilink as an example; emitted verbatim, the
    map would then contain live [[links]] and Obsidian would draw phantom edges
    from it (and create a stub note when one is clicked). Escaping the doubled
    brackets keeps the text readable without making a link.
    """
    safe = str(text).replace("|", "\\|").replace("\n", " ")
    return safe.replace("[[", "\\[\\[").replace("]]", "\\]\\]")


def _none(items: list[str]) -> list[str]:
    """Render an empty list of findings as （無）."""
    return items if items else ["（無）"]


def render(root: Path, infos: list[dict] | None = None) -> str:
    """Render the whole CODEMAP.md document as a string."""
    files = iter_py_files(root)
    index = build_index(files)
    if infos is None:
        infos = analyse(root, files, index)
    rev = reverse_index(infos)
    by_path = {info["path"]: info for info in infos}

    sys_path_hits = [f"`{i['path']}:{n}`" for i in infos for n in i["sys_path"]]
    v2_hits = [f"`{i['path']}:{n}`" for i in infos for n in i["v2"]]
    bom_hits = [f"`{i['path']}`" for i in infos if i["bom"]]
    big_hits = [f"`{i['path']}`（{i['lines']} 行）" for i in infos if i["lines"] > BIG_FILE_LINES]
    undoc = [(i["path"], undoc_public(i)) for i in infos if undoc_public(i)]
    broken = [f"`{i['path']}`：{i['parse_error']}" for i in infos if i["parse_error"]]

    n_symbols = sum(len(i["symbols"]) for i in infos)
    out = [
        HEADER,
        "",
        "# 程式碼地圖",
        "",
        f"掃描 `{'`、`'.join(SCAN_DIRS)}`；排除 `v2_import/`、`.tmp/`、`data/`。"
        f"共 {len(infos)} 個 `.py`、{n_symbols} 個類別／函式。",
        "",
        "> 要找某個函式：先看下面的「警告」與「全專案符號索引」，再跳到「檔案明細」。",
        "",
        "## 警告",
        "",
        "### 使用 `sys.path.insert`（會讓 `--check` 失敗）",
        "",
        *_none(sys_path_hits),
        "",
        "### import `v2_import`（會讓 `--check` 失敗）",
        "",
        *_none(v2_hits),
        "",
        "### 帶 BOM 的檔案",
        "",
        *_none(bom_hits),
        "",
        f"### 超過 {BIG_FILE_LINES} 行的檔案",
        "",
        *_none(big_hits),
        "",
        "### 沒有 docstring 的公開函式（按檔案）",
        "",
    ]
    if undoc:
        out += ["| 檔案 | 數量 |", "|---|---:|"]
        out += [f"| `{p}` | {n} |" for p, n in sorted(undoc)]
    else:
        out.append("（無）")
    out += [
        "",
        "### 無法用 `ast` 解析的檔案",
        "",
        *_none(broken),
        "",
        "## 全專案符號索引",
        "",
        "| 符號 | 種類 | 位置 | 說明 |",
        "|---|---|---|---|",
    ]
    for info in infos:
        for sym in info["symbols"]:
            name = f"`{sym['name']}`" if sym["kind"] == "function" else \
                   (f"`{sym['name']}`" if sym["kind"] == "class" else f"`{sym['name']}`")
            out.append(f"| {name} | {sym['kind']} | `{info['path']}:{sym['line']}` | {_cell(sym['doc'] or NO_DOC)} |")

    out += [
        "",
        "## 總覽",
        "",
        "| 檔案 | 行數 | 說明 | 符號數 |",
        "|---|---:|---|---:|",
    ]
    for info in infos:
        out.append(f"| `{info['path']}` | {info['lines']} | {_cell(info['doc'] or NO_DOC)} | {len(info['symbols'])} |")

    out += ["", "## 檔案明細", ""]
    for info in infos:
        out += [f"### `{info['path']}`", ""]
        out.append(f"- 行數：{info['lines']}")
        out.append(f"- 模組說明：{info['doc'] or NO_DOC}")
        out.append(f"- import 誰（repo 內）：{'、'.join(f'`{p}`' for p in info['resolved']) or '（無）'}")
        out.append(f"- 被誰 import：{'、'.join(f'`{p}`' for p in rev[info['path']]) or '（無）'}")
        if info["parse_error"]:
            out += ["", f"**無法解析**：{info['parse_error']}", ""]
            continue
        if info["symbols"]:
            out += ["", "| 符號 | 種類 | 行 | 簽名 | 說明 |", "|---|---|---:|---|---|"]
            for sym in info["symbols"]:
                prefix = "　└ " if sym["kind"] == "method" else ""
                out.append(
                    f"| {prefix}`{sym['name']}` | {sym['kind']} | {sym['line']} | "
                    f"{_cell(sym['sig'] or '')} | {_cell(sym['doc'] or NO_DOC)} |"
                )
        else:
            out += ["", "（沒有頂層類別或函式）"]
        out.append("")

    return "\n".join(out).rstrip("\n") + "\n"


# --------------------------------------------------------------------------- #
# command line
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    """Command-line entry point; returns the process exit code."""
    parser = argparse.ArgumentParser(
        description="產生 docs/CODEMAP.md（程式碼地圖）",
        epilog="--check 不寫檔；地圖過期或有 sys.path.insert／import v2_import 時以非零結束碼退出。",
    )
    parser.add_argument("--check", action="store_true", help="只檢查，不寫檔")
    parser.add_argument("--root", default=None, help="專案根目錄（預設為本腳本的上層）")
    parser.add_argument("--out", default=None, help="輸出路徑（預設 root/docs/CODEMAP.md）")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    out_path = Path(args.out) if args.out else root / DEFAULT_OUT

    files = iter_py_files(root)
    index = build_index(files)
    infos = analyse(root, files, index)
    content = render(root, infos)
    violations = [f"{i['path']}:{n} 使用 sys.path.insert" for i in infos for n in i["sys_path"]]
    violations += [f"{i['path']}:{n} import v2_import" for i in infos for n in i["v2"]]
    if not args.check:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"[written] {out_path}（{len(content.splitlines())} 行、{len(infos)} 個檔案）")
        if violations:
            print("[violation] 以下違反硬規則，--check 會失敗：")
            for v in violations:
                print(f"  - {v}")
        return 0

    failed = False
    if not out_path.exists():
        print(f"[missing] CODEMAP.md 不存在：{out_path}；請執行 python tools/build_codemap.py")
        failed = True
    else:
        current = out_path.read_text(encoding="utf-8")
        if current != content:
            print(f"[stale] CODEMAP.md 已過期：{out_path}；請執行 python tools/build_codemap.py")
            failed = True
    if violations:
        print("[violation] 違反硬規則：")
        for v in violations:
            print(f"  - {v}")
        failed = True

    if not failed:
        print("[ok] CODEMAP.md 是最新的，且沒有 sys.path.insert／import v2_import。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
