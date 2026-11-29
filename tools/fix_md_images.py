#!/usr/bin/env python3
"""把从文档导出的各章 Markdown 里的图片地址，改成仓库内 figures/ 的相对路径。

用法：
    python3 tools/fix_md_images.py articles/ch01.md articles/ch02.md ...
    python3 tools/fix_md_images.py articles/*.md

规则：图片的替代文字以“图 N-M”开头，就改指向 ../figures/chNN/fig-N-M.png。
找不到对应 PNG 的图片保持原样，并在终端提示。
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(r"!\[(图\s*(\d+)-(\d+)[^\]]*)\]\(([^)]*)\)")


def fix(path: pathlib.Path) -> None:
    text = path.read_text(encoding="utf-8")
    changed = 0

    def repl(m: re.Match) -> str:
        nonlocal changed
        alt, ch, n = m.group(1), int(m.group(2)), int(m.group(3))
        rel = f"figures/ch{ch:02d}/fig-{ch}-{n}.png"
        if not (ROOT / rel).exists():
            print(f"  [跳过] {path.name}: 没有 {rel}")
            return m.group(0)
        changed += 1
        return f"![{alt}](../{rel})"

    text = PAT.sub(repl, text)
    path.write_text(text, encoding="utf-8")
    print(f"{path.name}: 改了 {changed} 张图")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arg in sys.argv[1:]:
        fix(pathlib.Path(arg))
