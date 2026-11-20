"""Check note frontmatter against templates/NOTE_RULES.md.

Usage:  python tools/lint_notes.py [--missing] [root]

Exit code 1 if any ERROR. Notes without frontmatter are counted, and listed
with --missing (most existing notes predate the rules).

Skipped: the generated files docs/CODEMAP.md and docs/NOTE_INDEX.md (they carry
no frontmatter and are rebuilt by tools/), CLAUDE.md (a one-line pointer to AGENTS.md), and everything under v2_import/ (a
frozen copy of v2, not part of this vault's note graph). v2_import/ is still
searched when resolving [[links]], so a note may point at a v2 reference.
Standard library only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED = ("type", "purpose", "summary", "status", "date")
TYPES = {"結果報告", "證據彙整", "索引", "簡報配套", "交接", "對外文件", "規範"}
STATUSES = {"active", "history", "superseded"}
LINK_FIELDS = ("produced_by", "cites")
ROOT_ALLOWED = {"README.md", "AGENTS.md", "CLAUDE.md"}
SKIP_DIRS = {"node_modules", "plugins", "vendor", "templates", "__pycache__",
             "_archive", "archive", "v2_import"}
SKIP_FILES = {"docs/CODEMAP.md", "docs/NOTE_INDEX.md", "CLAUDE.md"}
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def skipped(rel: Path) -> bool:
    """True if this note is hidden, inside SKIP_DIRS, or a generated file."""
    return (any(p.startswith(".") or p in SKIP_DIRS for p in rel.parts[:-1])
            or rel.as_posix() in SKIP_FILES)


def parse_frontmatter(text: str):
    """Return (fields, body) or (None, text). Handles key: value, [..] lists, | blocks."""
    text = text.lstrip("﻿")
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None, text
    fields, key = {}, None
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).split(" #")[0].strip()
            fields[key] = "" if val in ("|", ">") else val
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + "\n" + line.strip()).strip()
    return fields, "\n".join(lines[end + 1:])


class Resolver:
    """Resolve a wikilink the way Obsidian does: by path suffix, else by file name."""

    def __init__(self, root: Path):
        self.files = [p.relative_to(root).as_posix() for p in root.rglob("*")
                      if p.is_file() and not p.relative_to(root).parts[0].startswith(".")]

    def find(self, target: str):
        """Return the file paths this wikilink may mean (empty if broken).

        v2_import/ is searched too, but it is a frozen reference copy: when a
        name matches both a real note and a v2 copy, the real note wins.
        """
        t = target.strip().replace("\\", "/")
        cands = [t] if Path(t).suffix else [t + ".md", t]
        hits = []
        for c in cands:
            if "/" in c:
                hits = [f for f in self.files if f == c or f.endswith("/" + c)]
            else:
                hits = [f for f in self.files if f.rsplit("/", 1)[-1] == c]
            if hits:
                break
        if len(hits) > 1:
            live = [h for h in hits if not h.startswith("v2_import/")]
            if live:
                return live
        return hits


def main(argv: list[str]) -> int:
    """Lint the vault; returns the process exit code (1 if any ERROR)."""
    show_missing = "--missing" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0] if args else Path(__file__).resolve().parents[1]).resolve()
    resolver = Resolver(root)

    notes, missing, problems = {}, [], []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if skipped(rel):
            continue
        fields, body = parse_frontmatter(path.read_text(encoding="utf-8", errors="replace"))
        if fields is None:
            missing.append(rel.as_posix())
        else:
            notes[rel.as_posix()] = (fields, body)
        if len(rel.parts) == 1 and rel.name not in ROOT_ALLOWED:
            problems.append(("WARN", rel.as_posix(), "放在根目錄；依 FOLDER_CONVENTIONS 移到研究資料夾或 docs/"))

    for name, (f, body) in notes.items():
        err = lambda msg: problems.append(("ERROR", name, msg))
        warn = lambda msg: problems.append(("WARN", name, msg))
        for k in REQUIRED:
            if not f.get(k):
                err(f"缺少必填欄位 {k}")
        if f.get("type") and f["type"] not in TYPES:
            err(f"type 不合法：{f['type']}")
        if f.get("status") and f["status"] not in STATUSES:
            err(f"status 不合法：{f['status']}")
        if f.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["date"]):
            err(f"date 格式應為 YYYY-MM-DD：{f['date']}")
        for k in LINK_FIELDS:
            raw = f.get(k, "")
            if raw.strip("[] "):
                targets = WIKILINK.findall(raw)
                if not targets:
                    err(f"{k} 要寫成 \"[[檔名]]\"：{raw}")
                for t in targets:
                    hits = resolver.find(t)
                    if not hits:
                        err(f"{k} 指向不存在的檔案：[[{t}]]")
                    elif len(hits) > 1:
                        warn(f"{k} 的 [[{t}]] 對應到 {len(hits)} 個檔案，請寫路徑")
                    elif k == "cites" and notes.get(hits[0], ({},))[0].get("status") == "superseded":
                        warn(f"引用了已被取代的筆記：[[{t}]]")
        flat_body = body.replace(",", "")
        for n in sorted(set(NUMBER.findall(f.get("summary", "")))):
            if n.replace(",", "") not in flat_body:
                warn(f"summary 的數字 {n} 沒有出現在內文")

    for level, name, msg in sorted(problems, key=lambda p: (p[0] != "ERROR", p[1])):
        print(f"{level:5}  {name}: {msg}")
    print(f"\n{len(notes)} 份有 frontmatter，{len(missing)} 份沒有"
          + ("" if show_missing else "（加 --missing 列出）"))
    if show_missing:
        for m in missing:
            print(f"  - {m}")
    n_err = sum(p[0] == "ERROR" for p in problems)
    print(f"{n_err} ERROR, {len(problems) - n_err} WARN")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
