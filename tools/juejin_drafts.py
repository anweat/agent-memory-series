#!/usr/bin/env python3
"""把 juejin-export/cli 里的正文批量建成掘金草稿（只建草稿，不发布）。

前置：
    python3 tools/build_juejin.py --images local --out ../juejin-export/cli
    npx @ganzhibin/juejin-cli auth setup
    npx @ganzhibin/juejin-cli auth login        # 浏览器里登录一次
    npx @ganzhibin/juejin-cli auth status       # 确认会话

用法：
    python3 tools/juejin_drafts.py --only ch02            # 先试一篇
    python3 tools/juejin_drafts.py                        # 全部（跳过已建过的）
    python3 tools/juejin_drafts.py --dry-run              # 只校验，不写远端
    python3 tools/juejin_drafts.py --src ../juejin-v3/cli --state ../.juejin-drafts-v3.json

每条命令都会打印 draft_id 与 preview_url，检查后到掘金编辑器里点发布。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "juejin-export" / "cli"
STATE = ROOT.parent / ".juejin-drafts.json"
HOME = ROOT.parent / ".juejin-cli"
CLI = ["npx", "--yes", "@ganzhibin/juejin-cli@latest", "--home", str(HOME)]

CATEGORY = "ai"                       # 人工智能
TAGS_DEFAULT = ["LLM", "Agent", "人工智能"]
TAGS_WIDE = ["LLM", "Agent", "人工智能"]   # AIGC 标签现在会被接口拒（限 1 个）

# 没有「一句话」小节的两篇，手写摘要（50–100 字）
MANUAL_BRIEF = {
    "00-合集介绍": "十二篇文章讲清楚 LLM agent 的记忆：从上下文窗口、压缩与索引，到写入、遗忘、离线整合与参数化记忆。"
                   "这套系列的每一章都配一个可以离线跑的实验页面。",
    "00-综述": "2026 年 11 月的记忆专题梳理：学术路线、云厂商与开源项目的实现形状、证据强度，"
               "以及按任务选型时该看哪几个指标。先看一页结论，再决定读哪一章。",
}


def first_image(md: str) -> str | None:
    m = re.search(r"!\[[^\]]*\]\(([^)]+)\)", md)
    return m.group(1) if m else None


def brief_of(md: str, key: str) -> str:
    if key in MANUAL_BRIEF:
        return MANUAL_BRIEF[key]
    m = re.search(r"^## 一句话\s*\n+(.+?)(?=\n## )", md, re.S | re.M)
    if not m:
        raise SystemExit(f"{key}: 找不到「一句话」小节，也没有手写摘要")
    para = m.group(1).strip().split("\n\n")[0]      # 只要第一段
    para = re.sub(r"\*\*|\*", "", re.sub(r"\s+", " ", para)).strip()
    out = ""
    for sent in re.split(r"(?<=[。；])", para):
        if len(out + sent) > 100:
            break
        out += sent
    out = out or para[:100]
    if len(out) < 50:
        raise SystemExit(f"{key}: 摘要只有 {len(out)} 字，需要手写")
    return out


def run(cmd: list[str]) -> dict:
    r = subprocess.run(cmd, capture_output=True, text=True)
    raw = (r.stdout or "").strip().split("\n")
    line = next((x for x in reversed(raw) if x.startswith("{")), "")
    if not line:
        return {"ok": False, "raw": (r.stdout or "")[-400:] + (r.stderr or "")[-400:]}
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return {"ok": False, "raw": line[:400]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="只处理这一篇，例如 ch02 或 00-综述")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="忽略本地记录，重复创建")
    ap.add_argument("--update", action="store_true", help="按本地记录更新已有草稿，不新建")
    ap.add_argument("--src", default=str(SRC), help="build_juejin.py --images local 的输出目录")
    ap.add_argument("--state", default=str(STATE), help="draft_id 记录文件")
    args = ap.parse_args()

    src_dir = pathlib.Path(args.src)
    state_file = pathlib.Path(args.state)
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}

    files = [("00-合集介绍", "00-合集介绍.md"), ("00-综述", "00-综述.md")]
    files += [(f"ch{i:02d}", f"ch{i:02d}.md") for i in range(1, 13)]
    if args.only:
        files = [x for x in files if x[0] == args.only]
        if not files:
            sys.exit(f"没有 {args.only} 这一篇")

    if args.update:
        if not state:
            sys.exit("没有本地草稿记录，先跑一次创建")
        for key, rec in state.items():
            name = {"00-合集介绍": "00-合集介绍.md", "00-综述": "00-综述.md"}.get(key, f"{key}.md")
            src = src_dir / name
            if not src.exists():
                print(f"跳过 {key}：找不到 {src.name}")
                continue
            print(f"\n→ 更新 {key}  {rec.get('title', '')}")
            res = run(CLI + ["draft", "update", rec["draft_id"], str(src), "--json"])
            if res.get("ok"):
                print(f"  已更新：{rec.get('preview_url')}")
            else:
                print("  失败：", json.dumps(res, ensure_ascii=False)[:300])
        return

    for key, name in files:
        if key in state and not args.force:
            print(f"跳过 {key}（已建过：{state[key].get('preview_url')}）")
            continue
        md = (src_dir / name).read_text(encoding="utf-8")
        src_name = {"00-合集介绍": "00-导读.md",
                    "00-综述": "00-综述-Agent记忆管理-2026-11.md"}.get(key, name)
        title = (ROOT / "articles" / src_name).read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip()
        brief = brief_of(md, key)
        tags = TAGS_WIDE if key in ("00-合集介绍", "00-综述") else TAGS_DEFAULT
        cover = first_image(md)

        cmd = CLI + ["draft", "create", str(src_dir / name),
                     "--title", title, "--brief", brief,
                     "--category", CATEGORY, "--tags", ",".join(tags), "--json"]
        if cover:
            cmd += ["--cover", cover]
        if args.dry_run:
            cmd += ["--dry-run"]

        print(f"\n→ {key}  {title}  （摘要 {len(brief)} 字，标签 {'/'.join(tags)}）")
        res = run(cmd)
        if not res.get("ok"):
            print("  失败：", json.dumps(res, ensure_ascii=False)[:500])
            continue
        data = res.get("data", {})
        if args.dry_run:
            print(f"  校验通过：分类 {data.get('input', {}).get('category_id')}，"
                  f"标签 {len(data.get('input', {}).get('tag_ids', []))} 个，"
                  f"本地图 {len(data.get('localImages', []))} 张")
            continue
        did = data.get("draft_id") or data.get("id")
        url = data.get("preview_url") or f"https://juejin.cn/editor/drafts/{did}"
        state[key] = {"draft_id": did, "preview_url": url, "title": title}
        state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  建好：{url}")

    if not args.dry_run:
        print(f"\n共 {len(state)} 篇草稿，记录在 {state_file}")


if __name__ == "__main__":
    main()
