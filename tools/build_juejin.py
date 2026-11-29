#!/usr/bin/env python3
"""把仓库里的正文转换成掘金可直接粘贴的 Markdown。

用法：
    python3 tools/build_juejin.py                    # 输出到 ../juejin-export
    python3 tools/build_juejin.py --out /tmp/jj      # 指定输出目录

做的事：
  1. 去掉 H1（标题填到掘金的「标题」框，标题清单写在发布清单里）
  2. 去掉章末的「配套实验 / 上一章 / 下一章」导航块（掘金里是死链）
  3. 公式 ```math 代码块 → $$ 块（掘金用 KaTeX，不认 ```math）
  4. 图片 `![alt](../figures/…)` → 插图占位 `> 〔插图 N：fig-x-y.png〕`，
     后面原有的斜体图注保留，用来在上传后核对
  5. 站内相对链接（chNN.md、带 # 锚点的章内/跨章链接、../labs/…、../index.html、
     ../LICENSE…）→ 纯文本，外部链接（http/https）原样保留
  6. 去掉只在 GitHub 上有意义的排版说明（导读里 math 代码块与可展开块的约定），
     导读把实验入口换成仓库地址；各章末尾的「源码依据」折叠块换成一行指向仓库的说明
  7. 文末加一行系列归属
  8. 生成 README-发布清单.md：每篇的标题、摘要、标签、字数、插图清单

输出目录建议放在仓库外，不要提交。
"""
import argparse
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / "articles"
REPO = "https://github.com/anweat/agent-memory-series"

INTERNAL = re.compile(
    r"(?<!!)\[([^\]]+)\]\("
    r"(?:(?:ch\d{2}\.md|00-导读\.md|00-综述[^)#]*\.md)(?:#[^)]*)?|#[^)]+"
    r"|\.\./labs/[^)]*|\.\./index\.html|\.\./figures/[^)]*"
    r"|\.\./LICENSE(?:-CODE)?|\.\./STYLE\.md)"
    r"\)"
)
IMAGE = re.compile(r"!\[([^\]]*)\]\((\.\./figures/([^)]+))\)")
MATH = re.compile(r"^```math\s*\n(.*?)^```\s*$", re.S | re.M)
NAV = re.compile(r"\n---\n\n\*\*配套实验\*\*.*\Z", re.S)
DETAILS = re.compile(r"\n*<details>.*?</details>\n*", re.S)
COMMENT = re.compile(r"<!--.*?-->\n?", re.S)

# 导读里只在 GitHub 上成立的说法，换成掘金版口径。
INTRO_EDITS = [
    ("正文的公式统一写成 math 代码块（三个反引号加 math 标记），GitHub 会直接渲染成公式；", ""),
    ("拆解末尾都有一个可展开的「源码依据」块，写明仓库与 commit、读了哪些目录，"
     "以及每条说法对应的 `文件:行号` 和没读到的东西。",
     "拆解末尾的「源码依据」（仓库与 commit、读了哪些目录、每条说法对应的 `文件:行号`，"
     "以及没读到的东西）放在仓库对应章节里。"),
    ("函数名、行号这些细节都放进拆解末尾可展开的「源码依据」块。",
     "函数名、行号这些细节都放进仓库对应章节的「源码依据」里。"),
    ("每章都有一个可以动手的配套实验，见[实验室总览](../index.html)"
     "（每章的实验页在 `labs/chNN/`，单文件、可离线打开）。",
     f"全系列的正文、配图和实验页都在仓库 [agent-memory-series]({REPO})；"
     "每章都有一个可以动手的配套实验，实验页在 `labs/chNN/`（总览是 `index.html`），"
     "单文件、可离线打开。"),
    ("各章拆解读过源码的仓库，commit 写在对应章的「源码依据」块里。",
     "各章拆解读过源码的仓库，commit 写在仓库对应章节的「源码依据」里。"),
    ("（commit 与 `文件:行号` 见各章拆解末尾的「源码依据」块）",
     "（commit 与 `文件:行号` 见仓库各章拆解末尾的「源码依据」）"),
    ("见本文末的[引用的项目与许可](#引用的项目与许可)。", "见本文末「引用的项目与许可」一节。"),
]

# 每篇的标签建议（掘金最多 5 个）
TAGS = {
    "ch01": ["LLM", "Agent", "注意力机制", "上下文窗口"],
    "ch02": ["LLM", "KV Cache", "模型压缩", "推理优化"],
    "ch03": ["LLM", "上下文工程", "摘要", "Agent"],
    "ch04": ["检索", "BM25", "向量检索", "RAG"],
    "ch05": ["知识图谱", "RAG", "检索", "Agent"],
    "ch06": ["Agent", "记忆系统", "LLM", "知识抽取"],
    "ch07": ["记忆系统", "遗忘机制", "Agent", "时间"],
    "ch08": ["Agent", "离线计算", "LLM", "记忆系统"],
    "ch09": ["Agent", "技能库", "LLM", "工作流"],
    "ch10": ["LLM", "测试时训练", "LoRA", "记忆"],
    "ch11": ["强化学习", "RAG", "推荐系统", "记忆"],
    "ch12": ["评测", "Benchmark", "Agent", "系统设计"],
    "survey": ["LLM", "Agent", "记忆系统", "综述"],
    "intro": ["LLM", "Agent", "记忆系统", "学习路线"],
}

# 与 tools/juejin_drafts.py 的 MANUAL_BRIEF 保持一致（发布清单里展示的摘要）
BRIEF_OVERRIDE = {
    "intro": "十二篇文章讲清楚 LLM agent 的记忆：从上下文窗口、压缩与索引，到写入、遗忘、离线整合与参数化记忆。"
             "这套系列的每一章都配一个可以离线跑的实验页面。",
    "survey": "2026 年 11 月的记忆专题梳理：学术路线、云厂商与开源项目的实现形状、证据强度，"
              "以及按任务选型时该看哪几个指标。先看一页结论，再决定读哪一章。",
}

FOOTER = {
    "intro": "本文是《Agent 记忆原理系列》的总目录，全系列共 12 章。",
    "survey": "本文是《Agent 记忆原理系列》的综述篇，全系列共 12 章另有正文。",
}


def transform(path: pathlib.Path, key: str, images_mode: str = "placeholder") -> tuple[str, str, list[tuple[int, str, str]]]:
    """返回 (标题, 正文, 插图清单)；插图清单是 (序号, 文件名, 图注)。"""
    text = path.read_text(encoding="utf-8")

    title = ""
    lines = text.split("\n")
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        lines = lines[1:]
    text = "\n".join(lines).lstrip("\n")

    if key == "intro":
        for old, new in INTRO_EDITS:
            if old not in text:
                raise SystemExit(f"导读里找不到待替换的原文，先核对：{old[:24]}…")
            text = text.replace(old, new)

    if key.startswith("ch"):
        n = int(key[2:])
        pointer = (
            "\n\n> **源码依据**：仓库 @ commit、读了哪些文件、每条说法的 `文件:行号`、没读到的部分，"
            f"见 [articles/{path.name}]({REPO}/blob/main/articles/{path.name}) 末尾的「源码依据」块。\n\n"
        )
        text = DETAILS.sub(lambda _: pointer, text)

    text = COMMENT.sub("", text)
    text = NAV.sub("", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # 公式：```math → $$
    text = MATH.sub(lambda m: "$$\n" + m.group(1).rstrip("\n") + "\n$$\n", text)

    # 图片：换占位，保留原有图注
    images: list[tuple[int, str, str]] = []

    def img(m: re.Match) -> str:
        alt, rel, name = m.group(1), m.group(2), m.group(3)
        images.append((len(images) + 1, name, alt))
        if images_mode == "local":
            return f"![{alt}]({(ROOT / 'figures' / name).as_posix()})"
        return f"> 〔插图 {len(images)}：figures/{name}〕"

    text = IMAGE.sub(img, text)

    # 表格前补空行（公式或段落紧贴表格时，掘金会吞掉表头）
    out_lines = []
    for line in text.split("\n"):
        if line.startswith("|") and out_lines and out_lines[-1].strip() and not out_lines[-1].startswith("|"):
            out_lines.append("")
        out_lines.append(line)
    text = "\n".join(out_lines)

    # 站内相对链接 → 纯文本
    text = INTERNAL.sub(r"\1", text)

    footer = FOOTER.get(key)
    if footer:
        text = text.rstrip("\n") + f"\n\n---\n\n*{footer}*\n"
    elif key.startswith("ch"):
        n = int(key[2:])
        text = text.rstrip("\n") + (
            f"\n\n---\n\n*本文是《Agent 记忆原理系列》第 {n} 章，全系列共 12 章。*\n"
        )

    return title, text, images


def abstract(text: str, key: str) -> str:
    """摘要：章取「## 一句话」那一段；导读/综述用手写摘要。"""
    if key in BRIEF_OVERRIDE:
        return BRIEF_OVERRIDE[key]
    if key.startswith("ch"):
        m = re.search(r"^## 一句话\s*\n+(.+?)(?=\n## )", text, re.S | re.M)
        if m:
            para = m.group(1).strip().split("\n\n")[0]
            return re.sub(r"\s+", " ", para)[:120]
    for para in text.split("\n\n"):
        p = para.strip()
        if p and not p.startswith(("#", ">", "|", "-", "!", "```")):
            return re.sub(r"\s+", " ", p)[:120]
    return ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT.parent / "juejin-export"))
    ap.add_argument("--images", choices=["placeholder", "local"], default="placeholder",
                    help="placeholder: 输出插图占位行；local: 保留本地图片链接，交给 juejin CLI 上传")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    jobs = [("intro", "00-导读.md"), ("survey", "00-综述-Agent记忆管理-2026-11.md")]
    jobs += [(f"ch{i:02d}", f"ch{i:02d}.md") for i in range(1, 13)]

    guide = [
        "# 掘金发布清单",
        "",
        "由 `tools/build_juejin.py` 生成。每篇一个 `.md`，直接粘进掘金 Markdown 编辑器即可；"
        "标题单独填，正文里已经去掉了 H1。",
        "",
        "发布顺序建议：先在掘金建专栏，再按第 0 章（导读）→ 1 → 12 的顺序发布，发布时带上专栏 ID；综述最后发。一篇文章最多进 3 个专栏。",
        "正文里的插图是占位行 `> 〔插图 N：figures/chNN/fig-x-y.png〕`，上传完图片后把这一行替换成图片，"
        "保留下面那行斜体图注；用 `--images local` 生成时插图保留本地路径，由 `tools/juejin_drafts.py` 交给 CLI 上传。",
        "每章末尾原「源码依据」折叠块（GitHub 专用）已换成一行指向仓库的说明；文末的实验室索引已去掉，"
        "仓库地址与实验页只在导读里提一次。",
        "",
        "| 文件 | 标题 | 字数 | 插图 | 建议标签 |",
        "| --- | --- | --- | --- | --- |",
    ]
    detail = []

    for key, name in jobs:
        src = ART / name
        title, body, images = transform(src, key, args.images)
        dst = out / (("00-合集介绍.md" if key == "intro" else
                      "00-综述.md" if key == "survey" else f"{key}.md"))
        dst.write_text(body, encoding="utf-8")

        chars = len(re.sub(r"\s", "", body))
        tags = "、".join(TAGS.get(key, []))
        guide.append(f"| `{dst.name}` | {title} | {chars:,} | {len(images)} | {tags} |")

        detail += ["", f"## {dst.name}", "", f"- **标题**：{title}",
                   f"- **摘要**：{abstract(body, key)}", f"- **标签**：{tags}",
                   f"- **字数**：约 {chars:,} 字，插图 {len(images)} 张", ""]
        if images:
            detail += ["| # | 文件 | 图注 |", "| --- | --- | --- |"]
            detail += [f"| {i} | `figures/{n}` | {alt} |" for i, n, alt in images]

    (out / "README-发布清单.md").write_text("\n".join(guide + detail) + "\n", encoding="utf-8")
    print(f"输出到 {out}")
    for f in sorted(out.glob("*.md")):
        print("  ", f.name, f"{f.stat().st_size:,}B")


if __name__ == "__main__":
    main()
