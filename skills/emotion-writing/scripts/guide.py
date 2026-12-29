"""Select short craft notes and, optionally, a case from the bundled romance library."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

BASE = Path(__file__).resolve().parents[1]


def normalize(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text).casefold())


def load_pages(group, base=BASE):
    """A topic is one Markdown file. Its header is separate from the prose."""
    pages = {}
    for path in sorted((base / "references" / group).glob("*.md")):
        if path.is_symlink():
            continue
        header, _, body = path.read_text(encoding="utf-8-sig").partition("\n\n")
        lines = header.splitlines()
        if not lines or not lines[0].startswith("# ") or not body.strip():
            raise ValueError(f"{path.name} 需要标题、空行和正文")
        title = lines[0][2:].strip()
        if not title or title == "通用" or title in pages:
            raise ValueError(f"{path.name} 缺少标题、使用保留名或标题重复")
        meta = {}
        for line in lines[1:]:
            key, sep, value = line.partition("｜")
            if not sep or not value.strip() or key not in ("检索词", "配套技能") or key in meta:
                raise ValueError(f"{path.name} 头部格式有误，请参考 references/extend.md")
            meta[key] = value.strip()
        if not meta.get("检索词"):
            raise ValueError(f"{path.name} 缺少检索词")
        record = {"标题": title, "路径": path.relative_to(base).as_posix(),
                  "检索词": meta["检索词"].split(), "正文": body.strip()}
        if "配套技能" in meta:
            skill = meta["配套技能"]
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill):
                raise ValueError(f"{path.name} 配套技能名无效")
            record["配套技能"] = skill
            record["已安装"] = (base.parent / skill / "SKILL.md").is_file()
        pages[title] = record
    return pages


def rank(query, pages, *, line=False, feeling=False):
    """Keywords suggest a page. An ambiguous relationship never defaults to romance."""
    text = normalize(query)
    vocab = {title: {normalize(s) for s in [title, *p["检索词"]]}
             for title, p in pages.items()}
    terms = set().union(*vocab.values())
    if not terms:
        return []
    pattern = "|".join(map(re.escape, sorted(terms, key=lambda s: (-len(s), s))))
    if line or feeling:
        # Only short exclusions. Complex requests can specify each axis explicitly.
        text = re.sub(r"(?:不要|别|不想)(?:把|将)([^。！？，,]{1,20}?)(?:写成|改成|当成)(?:" +
                      pattern + r")", r"\1", text)
        prefix = r"(?:不要|别|不想|不是|非|不写|没有|无|不谈|不加|避免)"
        if feeling:
            text = text.replace("不安心", "不安")
            prefix += r"(?:再|很|太)?"
            text = re.sub(r"(?:不太|不|并不|没那么)(?:" + pattern + r")", "", text)
        text = re.sub(prefix + r"(?:写成|发展成|变成|谈|走|加|写|有|任何){0,3}"
                      r"(?:" + pattern + r")", "", text)
    if line:
        text = text.replace("小朋友", "")
    # Consume the longest phrase first, so 女朋友 does not trigger 朋友 as well.
    found = {}
    for match in re.finditer(pattern, text):
        found.setdefault(match.group(), match.start())
    hits = []
    general = {"像ai", "ai味", "ai感", "不自然", "生硬", "读者", "喜欢吗", "好看吗"}
    for title, words in vocab.items():
        seen = words.intersection(found)
        if seen:
            score = sum(1 if w in general else len(w) for w in seen)
            hits.append((-score, min(found[w] for w in seen), title))
    return [title for _, _, title in sorted(hits)]


def case_notes(query, pair, base=BASE):
    """Only invoke the shipped lookup, never code from a topic or a project note."""
    filename = base.parent / "galgame-romance" / "scripts" / "lookup.py"
    if not filename.is_file() or filename.resolve() != filename:
        return [], "未找到同目录的爱情检索脚本，保留通用方法和关系提示。"
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", str(filename), "--deep", "--json"]
    cmd += ["--pair"] if pair else ["-n", "1"]
    try:
        result = subprocess.run(cmd + ["--", query], capture_output=True, encoding="utf-8",
                                check=True, timeout=15)
        rows = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError("爱情检索未完成，请核对本机的 galgame-romance 版本") from exc
    fields = ("id", "标题", "阶段", "类型", "层级", "写法", "回收", "失效", "对读")
    cases = [{key: row[key] for key in fields if key in row} for row in rows if row["层级"] == "精读"]
    return cases, "" if cases else "没有符合条件的精读卡。请保留材料缺口，不用简介补齐。"


def guide(query="", line=None, craft=None, case=None, pair=False, base=BASE, *, feelings=None):
    lines = load_pages("lines", base)
    methods = load_pages("craft", base)
    moods = load_pages("feelings", base)
    hints = []
    if line is None:
        found = rank(query, lines, line=True)
        if len(found) == 1:
            line = found[0]
        elif found:
            hints.append("涉及多条情感线，先看通用技法，可用 --line 分别指定。")
    elif line != "通用" and line not in lines:
        raise ValueError("未知情感线。用 --list 查看名称，或指定 --line 通用。")
    if craft and craft not in methods:
        raise ValueError("未知技法。用 --list 查看名称。")
    selected = [craft] if craft else rank(query, methods)[:1]
    if feelings is None:
        feelings = rank(query, moods, feeling=True)
        if len(feelings) > 2:
            hints.append("涉及多种感受，先取两篇。可重复使用 --feeling 指定要看的感受。")
            feelings = feelings[:2]
    elif any(name not in moods for name in feelings):
        raise ValueError("未知感受。用 --list 查看名称。")
    topic = lines.get(line)
    notes = []
    if pair and not case:
        raise ValueError("--pair 需要 --case 和具体检索词")
    if case is not None:
        if not case.strip():
            raise ValueError("请给 --case 提供具体的检索词")
        if not topic or line != "爱情" or topic.get("配套技能") != "galgame-romance":
            hints.append("当前未选爱情线，不调用爱情资料。")
        else:
            if pair and "《" in case:
                pair = False
                hints.append("指定了作品，已跳过跨作品对读。")
            notes, message = case_notes(case, pair, base)
            if message:
                hints.append(message)
    if not selected and not feelings and topic is None and not hints:
        hints.append("没有匹配的专题。可直接使用通用写作方法，或用 --list 查看收录范围。")
    return {"技法": [methods[k] for k in selected], "情感线": topic,
            "感受": [moods[k] for k in dict.fromkeys(feelings)], "精读卡": notes, "提示": hints}


def catalog(base=BASE):
    return {name: [{k: v for k, v in entry.items() if k != "正文"}
                   for entry in load_pages(folder, base).values()]
            for name, folder in [("技法", "craft"), ("情感线", "lines"), ("感受", "feelings")]}


def display(result, listing):
    for group in ("技法", "情感线", "感受"):
        rows = result[group]
        if not isinstance(rows, list):
            rows = [rows] if rows else []
        for page in rows:
            print(group, "·", page["标题"], " ", page["路径"])
            if listing:
                print("  " + " ".join(page["检索词"]))
            else:
                print(page["正文"])
            if "配套技能" in page:
                print("配套技能", page["配套技能"], "可用" if page["已安装"] else "未在同目录找到")
            print()
    for row in result.get("精读卡", []):
        print(row["id"], row["标题"])
        for key in ("写法", "回收", "失效"):
            print(key + "｜" + row[key])
    pairs = result.get("精读卡")
    if pairs and "对读" in pairs[0]:
        print("对读｜" + pairs[0]["对读"])
    for message in result.get("提示", []):
        print(message)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="按写作问题和情感线查阅本机写作笔记")
    parser.add_argument("query", nargs="*", help="简短情境或写作问题")
    parser.add_argument("--line", help="情感线名称，或用「通用」跳过关系专题")
    parser.add_argument("--craft", help="指定一篇技法")
    parser.add_argument("--feeling", action="append", help="按感受找写法，可重复指定")
    parser.add_argument("--case", help="仅爱情线，指定精读卡检索词")
    parser.add_argument("--pair", action="store_true", help="为爱情案例附另一种可能")
    parser.add_argument("--list", action="store_true", help="列出技法、情感线、感受与配套技能")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.list:
            result = catalog()
        else:
            result = guide(" ".join(args.query), args.line, args.craft, args.case, args.pair,
                           feelings=args.feeling)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        display(result, args.list)


if __name__ == "__main__":
    main()
