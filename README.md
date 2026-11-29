# Agent 记忆原理系列

> 记忆 = 压缩 + 索引。各种记忆方法的区别，主要看它们落在三个轴的哪个位置：
>
> 1. **压缩到哪里**：文本 → KV 缓存 → 模型权重
> 2. **为什么而压缩**：忠实还原过去 → 预测未来用得上什么
> 3. **读写闭环**：静态语料 → 系统自己写、自己读（自我强化、曝光偏差、污染、漂移）

讲 LLM agent 记忆机制的系列文章：12 章正文、一篇学术与工业界专题综述（2026-11）、配图，以及每章一个可离线运行的交互实验页。

## 内容

- **正文**：12 章，逐章见下方目录；每章末尾有一节「拆解」，钉在固定 commit 上读一个开源项目的源码，用自然语言讲它怎么做一件具体的事（commit 与 `文件:行号` 在拆解末尾可展开的「源码依据」块里）；配图放在正文里对应的段落旁边。系列入口见 [`articles/00-导读.md`](articles/00-导读.md)。
- **综述**：[`articles/00-综述-Agent记忆管理-2026-11.md`](articles/00-综述-Agent记忆管理-2026-11.md)。
- **出处与许可**：数字的出处写在正文数字旁边；文中点名的开源项目及其许可证列在[导读末尾](articles/00-导读.md#引用的项目与许可)。
- **实验页**：总览 [`index.html`](index.html)，各章在 `labs/chNN/`。页面里的数据是示例，模型做了简化，只用来演示机制。

## 目录

| 章 | 主题 | 正文 | 实验 |
| --- | --- | --- | --- |
| 1 | 上下文窗口：最底层的记忆 | [ch01](articles/ch01.md) | [lab](labs/ch01/index.html) |
| 2 | 模型内的压缩（KV 淘汰、记忆 token、SSM） | [ch02](articles/ch02.md) | [lab](labs/ch02/index.html) |
| 3 | 文本层的压缩（摘要、分层摘要、compaction、分页） | [ch03](articles/ch03.md) | [lab](labs/ch03/index.html) |
| 4 | 索引与检索（BM25、中文分词、向量 ANN、RRF、重排） | [ch04](articles/ch04.md) | [lab](labs/ch04/index.html) |
| 5 | 结构化索引（图 PPR、社区摘要、层次目录、关键词触发） | [ch05](articles/ch05.md) | [lab](labs/ch05/index.html) |
| 6 | 写入：从原文到提炼（事实抽取、CRUD、状态表、画像） | [ch06](articles/ch06.md) | [lab](labs/ch06/index.html) |
| 7 | 时间、遗忘与生命周期 | [ch07](articles/ch07.md) | [lab](labs/ch07/index.html) |
| 8 | 离线整合（做梦） | [ch08](articles/ch08.md) | [lab](labs/ch08/index.html) |
| 9 | 程序性记忆（技能、工作流、教训） | [ch09](articles/ch09.md) | [lab](labs/ch09/index.html) |
| 10 | 参数化记忆（TTT、快速权重、在线 LoRA） | [ch10](articles/ch10.md) | [lab](labs/ch10/index.html) |
| 11 | 可学习的记忆管理 | [ch11](articles/ch11.md) | [lab](labs/ch11/index.html) |
| 12 | 评测与系统设计 | [ch12](articles/ch12.md) | [lab](labs/ch12/index.html) |

## 仓库结构

```
articles/        正文、导读与综述（Markdown）
figures/chNN/    各章配图：fig-N-M.svg 源文件 + fig-N-M.png 导出，README.md 是该章配图设计说明
figures/report/  综述配图
labs/chNN/       各章实验页，单文件 HTML，不依赖外部资源
index.html       实验页总览
tools/           辅助脚本（修正导出稿图片路径、生成掘金版正文）
STYLE.md         配图与实验页的风格约定
```

## 本地预览

实验页直接用浏览器打开即可；也可以在仓库根目录运行 `python3 -m http.server 8000` 后访问 `http://localhost:8000`。

## 勘误

论文编号、年份和数字已按正文里随数字给出的出处核对。发现错误欢迎提 issue，勘误直接改在正文里。

## 许可

| 范围 | 许可 |
| --- | --- |
| 正文 `articles/`、配图 `figures/`、`STYLE.md` | [CC BY-NC-SA 4.0](LICENSE) |
| 实验页 `labs/`、`index.html`、脚本 `tools/` | [MIT](LICENSE-CODE) |

文中引用的第三方项目各自的许可见[导读末尾的「引用的项目与许可」](articles/00-导读.md#引用的项目与许可)。
