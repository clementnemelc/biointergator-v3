"""Build docs/NOTE_INDEX.md: the directed note graph, as text an agent can read.

Usage:
    python tools/build_note_index.py            # regenerate docs/NOTE_INDEX.md
    python tools/build_note_index.py --check    # do not write; exit non-zero if stale

Obsidian's graph view is for people; this file is the same graph written down, so
an agent can see what a note depends on and what depends on it without opening
every file.

parse_frontmatter / Resolver / skipped are reused from tools/lint_notes.py. Run
as a script, Python puts this folder on sys.path, so `from lint_notes import ...`
works without sys.path.insert.

Links into v2_import/ are real files but not notes (that folder is a frozen copy
of v2 and is never linted), so those edges cannot have a note at the far end.
They are listed separately under 「外部參考（v2_import）」 instead of being
silently dropped.

Output is deterministic: everything is sorted and no timestamp is written.
Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from lint_notes import Resolver, parse_frontmatter, skipped

HEADER = "自動產生，請勿手動編輯；用 `python tools/build_note_index.py` 更新"
DEFAULT_OUT = Path("docs") / "NOTE_INDEX.md"
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
LINK_FIELDS = ("produced_by", "cites")
TYPE_ORDER = ("索引", "證據彙整", "結果報告", "交接", "對外文件", "簡報配套", "規範")
UNSORTED_TYPE = "（未分類）"
MAX_MERMAID_NODES = 60
GENERIC_STEMS = {"readme", "index"}


# --------------------------------------------------------------------------- #
# reading the vault
# --------------------------------------------------------------------------- #
def collect_notes(root: Path) -> dict[str, dict]:
    """Every note that has frontmatter, keyed by repo-relative posix path."""
    notes: dict[str, dict] = {}
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if skipped(rel):
            continue
        fields, body = parse_frontmatter(path.read_text(encoding="utf-8", errors="replace"))
        if fields is None:
            continue
        notes[rel.as_posix()] = {"fields": fields, "body": body}
    return notes


def collect_edges(notes: dict[str, dict], resolver: Resolver):
    """Sort every wikilink into note-to-note, external, and broken edges."""
    internal, external_v2, external_other, broken = [], [], [], []
    for name in sorted(notes):
        fields = notes[name]["fields"]
        for field in LINK_FIELDS:
            raw = fields.get(field, "")
            if not raw.strip("[] "):
                continue
            for target in WIKILINK.findall(raw):
                hits = resolver.find(target)
                if not hits:
                    broken.append((name, field, target, None))
                    continue
                for hit in hits:
                    if hit in notes:
                        internal.append((name, field, hit))
                    elif hit.startswith("v2_import/"):
                        external_v2.append((name, field, hit))
                    else:
                        external_other.append((name, field, hit))
    return (sorted(set(internal)), sorted(set(external_v2)),
            sorted(set(external_other)), sorted(set(broken)))


def build_maps(notes: dict[str, dict], internal: list[tuple]):
    """Upstream (what a note rests on) and downstream (what rests on it)."""
    upstream = {n: {"produced_by": [], "cites": []} for n in notes}
    downstream = {n: {"cited_by": [], "produces": []} for n in notes}
    for src, field, dst in internal:
        upstream[src][field].append(dst)
        downstream[dst]["cited_by" if field == "cites" else "produces"].append(src)
    for maps in (upstream, downstream):
        for values in maps.values():
            for key, items in values.items():
                values[key] = sorted(set(items))
    return upstream, downstream


def isolated_nodes(notes: dict[str, dict], internal: list[tuple],
                   external: list[tuple] = ()) -> list[str]:
    """Notes with no edge at all: nothing links to them and they link nowhere.

    A link into v2_import/ still counts as a link out, so such a note is not
    isolated even though its target is not a node.
    """
    linked = set()
    for src, _field, dst in internal:
        linked.add(src)
        linked.add(dst)
    for src, _field, _dst in external:
        linked.add(src)
    return [n for n in sorted(notes) if n not in linked]


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _type_of(note: dict) -> str:
    value = note["fields"].get("type", "").strip()
    return value if value in TYPE_ORDER else UNSORTED_TYPE


def _cell(text: str) -> str:
    """Make a value safe inside a Markdown table cell."""
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _links(paths: list[str]) -> str:
    return "、".join(f"`{p}`" for p in paths) if paths else "（無）"


def _label_map(notes: dict[str, dict], names: list[str]) -> dict[str, str]:
    """A short, unique label per note: the file stem, or its path if ambiguous."""
    def short(name: str) -> str:
        stem = Path(name).stem
        # "README" alone says nothing; keep the folder in that case
        return name[:-len(".md")] if stem.lower() in GENERIC_STEMS else stem

    labels = {n: short(n) for n in names}
    counts: dict[str, int] = {}
    for label in labels.values():
        counts[label] = counts.get(label, 0) + 1
    return {n: (labels[n] if counts[labels[n]] == 1 else n) for n in names}


def mermaid(notes: dict[str, dict], internal: list[tuple]) -> str:
    """A Mermaid flow chart of the active notes, or a note saying why not."""
    active = [n for n in sorted(notes) if notes[n]["fields"].get("status") == "active"]
    if len(active) > MAX_MERMAID_NODES:
        return (f"（`status: active` 的筆記有 {len(active)} 份，超過 {MAX_MERMAID_NODES} 份，"
                f"省略關係圖；請看上面的「上下游」清單。）")
    ids = {n: f"n{i}" for i, n in enumerate(active)}
    labels = _label_map(notes, active)
    lines = ["```mermaid", "graph LR"]
    for name in active:
        label = labels[name].replace('"', "'")
        lines.append(f'    {ids[name]}["{label}"]')
    edges = sorted({(s, d) for s, _f, d in internal if s in ids and d in ids})
    for src, dst in edges:
        lines.append(f"    {ids[src]} --> {ids[dst]}")
    lines.append("```")
    return "\n".join(lines)


def render(root: Path) -> str:
    """Render the whole NOTE_INDEX.md document as a string."""
    notes = collect_notes(root)
    resolver = Resolver(root)
    internal, external_v2, external_other, broken = collect_edges(notes, resolver)
    upstream, downstream = build_maps(notes, internal)
    isolated = isolated_nodes(notes, internal, external_v2 + external_other)

    by_status: dict[str, int] = {}
    for note in notes.values():
        status = note["fields"].get("status", "") or "（無）"
        by_status[status] = by_status.get(status, 0) + 1
    status_line = "、".join(f"{k} {v}" for k, v in sorted(by_status.items()))

    out = [
        HEADER,
        "",
        "# 筆記索引",
        "",
        f"{len(notes)} 份筆記（{status_line}）、{len(internal)} 條筆記之間的邊、"
        f"{len(isolated)} 個孤立節點、{len(external_v2)} 條指向 `v2_import/` 的外部參考。",
        "",
        "> 箭頭方向與 `templates/NOTE_RULES.md` 一致：從這份筆記指向它的依據。",
        "",
        "## 依 type 分組",
        "",
    ]
    groups: dict[str, list[str]] = {}
    for name in sorted(notes):
        groups.setdefault(_type_of(notes[name]), []).append(name)
    for type_name in list(TYPE_ORDER) + [UNSORTED_TYPE]:
        names = groups.get(type_name)
        if not names:
            continue
        out += [f"### {type_name}", "", "| 筆記 | status | purpose |", "|---|---|---|"]
        for name in names:
            fields = notes[name]["fields"]
            out.append(f"| `{name}` | {_cell(fields.get('status') or '（無）')} | "
                       f"{_cell(fields.get('purpose') or '（無）')} |")
        out.append("")

    out += ["## 上下游", ""]
    for name in sorted(notes):
        fields = notes[name]["fields"]
        out += [
            f"### `{name}`",
            "",
            f"- type：{_cell(fields.get('type') or '（無）')}｜status：{_cell(fields.get('status') or '（無）')}",
            f"- 上游（`produced_by`）：{_links(upstream[name]['produced_by'])}",
            f"- 上游（`cites`）：{_links(upstream[name]['cites'])}",
            f"- 下游（誰 `cites` 它）：{_links(downstream[name]['cited_by'])}",
            f"- 下游（它產生了誰）：{_links(downstream[name]['produces'])}",
            "",
        ]

    out += ["## 孤立節點", "", "沒有任何連入或連出的筆記：", ""]
    if isolated:
        out += [f"- `{n}`（{_cell(notes[n]['fields'].get('type') or '（無）')}，"
                f"{_cell(notes[n]['fields'].get('status') or '（無）')}）" for n in isolated]
    else:
        out.append("（無）")
    out.append("")

    out += [
        "## 外部參考（v2_import）",
        "",
        "這些邊的終點是 `v2_import/` 裡的檔案。它們是 v2 的冷凍副本，**不是這張圖的節點**"
        "（lint 不會檢查它們，這裡也沒有它們的 frontmatter），所以獨立列出來，而不是當成節點畫進圖裡。",
        "",
    ]
    if external_v2:
        out += ["| 來源筆記 | 欄位 | 目標 |", "|---|---|---|"]
        out += [f"| `{src}` | `{field}` | `{dst}` |" for src, field, dst in external_v2]
    else:
        out.append("（無）")
    out.append("")

    if external_other:
        out += ["## 其他非筆記目標", "",
                "指向既不是筆記、也不在 `v2_import/` 的檔案（例如腳本）：", "",
                "| 來源筆記 | 欄位 | 目標 |", "|---|---|---|"]
        out += [f"| `{src}` | `{field}` | `{dst}` |" for src, field, dst in external_other]
        out.append("")

    if broken:
        out += ["## 無法解析的連結", "",
                "lint 會把這些當成 ERROR；節錄於此方便一次修完：", "",
                "| 來源筆記 | 欄位 | 目標 |", "|---|---|---|"]
        out += [f"| `{src}` | `{field}` | `[[{target}]]` |" for src, field, target, _ in broken]
        out.append("")

    out += ["## 關係圖（status: active）", "", mermaid(notes, internal), ""]
    return "\n".join(out).rstrip("\n") + "\n"


# --------------------------------------------------------------------------- #
# command line
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    """Command-line entry point; returns the process exit code."""
    parser = argparse.ArgumentParser(
        description="產生 docs/NOTE_INDEX.md（筆記有向圖）",
        epilog="--check 不寫檔；NOTE_INDEX.md 過期或不存在時以非零結束碼退出。",
    )
    parser.add_argument("--check", action="store_true", help="只檢查，不寫檔")
    parser.add_argument("--root", default=None, help="專案根目錄（預設為本腳本的上層）")
    parser.add_argument("--out", default=None, help="輸出路徑（預設 root/docs/NOTE_INDEX.md）")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    out_path = Path(args.out) if args.out else root / DEFAULT_OUT
    content = render(root)

    if not args.check:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"[written] {out_path}（{len(content.splitlines())} 行）")
        return 0

    if not out_path.exists():
        print(f"[missing] NOTE_INDEX.md 不存在：{out_path}；請執行 python tools/build_note_index.py")
        return 1
    if out_path.read_text(encoding="utf-8") != content:
        print(f"[stale] NOTE_INDEX.md 已過期：{out_path}；請執行 python tools/build_note_index.py")
        return 1
    print("[ok] NOTE_INDEX.md 是最新的。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
