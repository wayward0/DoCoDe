"""Download the reading list from arXiv and (re)generate papers/README.md.

    python3 papers/fetch.py

Only the standard library is used. Each arXiv id is first checked against the
official arXiv API: if the real title does not contain the expected keyword,
the entry is reported and skipped, so a mistyped id can never silently put the
wrong paper into the list. PDFs already on disk are not downloaded again.
arXiv asks for at most one request every three seconds; the script complies.
"""

from __future__ import annotations

import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
USER_AGENT = "docode-reading-list/0.1 (course project; polite, 1 request per 3 s)"
ATOM = {"a": "http://www.w3.org/2005/Atom"}

TIERS = {
    "A": "开题前精读（9/29 之前）",
    "B": "方法相关：约束解码（开题前读摘要和方法节，10 月精读）",
    "C": "背景与相关工作（写开题动机和相关工作时查阅）",
    "D": "2026 年的直接竞争工作（读摘要，知道别人做到哪了）",
}

# (tier, arXiv id, keyword the real title must contain, file slug, venue, why read it)
PAPERS = [
    ("A", "2304.11477", "LLM+P", "llm-plus-p", "arXiv 2023",
     "整条管线的原型：LLM 把自然语言翻成 PDDL problem，交给经典规划器求解。我们的 L0 基线就是它。重点读方法节和实验设置。"),
    ("A", "2407.03321", "Planetarium", "planetarium", "NAACL 2025",
     "主数据集和主指标（语义等价性）的来源。重点：等价性怎么判定；GPT-4o 的 96% 可解析 / 94% 可求解 / 25% 语义正确。"),
    ("A", "2412.09879", "Limit of Language Models", "limit-of-formalizers", "ACL 2025",
     "错误类型分析；弱模型普遍死于语法错误；把 constrained decoding 列为未来方向——开题里'研究空白'的直接依据。"),
    ("A", "2505.14763", "Unifying Inference-Time", "unifying-inference-time", "arXiv 2025",
     "PDDL 语法约束解码目前唯一的已有结果（BlocksWorld 持平、Logistics 归零），也是最强基线（中间表示、求解器反馈）的来源。"),
    ("A", "2305.13971", "Grammar-Constrained Decoding", "gcd-geng", "EMNLP 2023",
     "约束解码的基础论文。读懂'每一步屏蔽不合法 token'的机制，以及按输入生成语法（input-dependent grammar）的概念。"),

    ("B", "2504.09246", "Type-Constrained", "type-constrained-codegen", "PLDI 2025",
     "超越上下文无关语法、做类型约束的代表作（代码生成）。我们的 L3 是它在规划语言上的类比。"),
    ("B", "2607.18357", "Decode-Time Grammars", "decode-time-grammars", "arXiv 2026",
     "与 L3 机制最接近的工作：前文声明的符号进入后文语法（SQL / P4 等）。必须引用并说清差异。"),
    ("B", "2502.09061", "CRANE", "crane", "ICML 2025",
     "约束会损害推理；先自由推理、再约束输出。我们 L4 的依据。"),
    ("B", "2405.21047", "Grammar-Aligned", "grammar-aligned-decoding", "NeurIPS 2024",
     "从理论上解释约束解码为什么会扭曲模型的输出分布。RQ3 的依据。"),
    ("B", "2408.02442", "Speak Freely", "let-me-speak-freely", "EMNLP 2024 Industry",
     "格式约束降低推理表现的实证研究。RQ3 的依据。"),

    ("B", "2403.06988", "Non-Invasive", "domino", "ICML 2024",
     "约束与模型的分词习惯不对齐会扭曲生成；约束应当'最小侵入'。我们在 L3 阶段边界上观察到的现象 A 属于这一类，必须引用并说清区别。"),

    ("C", "2503.18971", "Planning Formalizers", "formalizers-survey", "Findings of ACL 2025",
     "本方向的综述。不用通读，写相关工作时按图索骥。"),
    ("C", "2402.01817", "LLM-Modulo", "llm-modulo", "ICML 2024",
     "'LLM 不能规划，但能帮助规划'的立场论文。开题动机部分的核心引用。"),
    ("C", "2409.13373", "Can LRMs", "lrm-o1-planbench", "arXiv 2024",
     "推理模型（o1）在规划上改变了什么、没改变什么。用来回应'现在的模型已经会规划了'这类质疑。"),
    ("C", "2510.05486", "under Constraints", "cope-constraints", "arXiv 2025",
     "只加一句自然语言约束，规划和形式化的表现就普遍减半。说明问题远未解决。"),
    ("C", "2305.14909", "World Models", "guan-world-models", "NeurIPS 2023",
     "让 LLM 生成 domain 文件的代表作。我们不做这个设定，但相关工作里要提。"),
    ("C", "2603.23844", "Higher-Order", "higher-order-formalizers", "arXiv 2026",
     "指出现有基准题目与 PDDL 一一对应、过于简单；大规模问题上直接生成会失败。"),
    ("C", "2308.06391", "Dynamic Planning", "llm-dp", "arXiv 2023",
     "LLM + 符号规划器的闭环重规划（ALFWorld）。重规划实验 的背景。"),
    ("C", "2505.13126", "Partially Observable", "pddlego-plus", "Findings of ACL 2026",
     "部分可观测环境下的迭代形式化（PDDLego+）。做重规划实验 之前读。"),
    ("C", "2407.12979", "Environment Interaction", "env-interaction-pddl", "NeurIPS 2024",
     "用环境交互的反馈迭代修正 LLM 生成的 PDDL。重规划实验 的背景。"),

    ("D", "2606.29700", "Planner-in-the-Loop", "planner-in-the-loop", "arXiv 2026-06",
     "规划器反馈 + 微调（LoRA / DPO）做 NL→PDDL。走的是训练路线，与我们的解码路线互补。"),
    ("D", "2606.21740", "Orchestrator", "training-the-orchestrator", "arXiv 2026-06",
     "监督训练一个端到端 PDDL 规划的调度模型。"),
    ("D", "2608.21897", "Solver Feedback", "multi-role-rl", "arXiv 2026-08",
     "用求解器反馈做多角色强化学习，无需人工标注。"),
    ("D", "2609.09898", "Grounded Evaluation", "grounded-eval-repair", "arXiv 2026-09",
     "指出'可解析、可求解'不等于'忠实于原意'；结构化修复。与我们对评测指标的立场一致。"),
]


def fetch(url: str, timeout: int = 60, attempts: int = 5) -> bytes:
    """GET with patient retries: the arXiv API intermittently answers 406 / 5xx."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except OSError as error:  # URLError, HTTPError and timeouts are all OSError
            if attempt == attempts:
                raise
            wait = 15 * attempt
            print(f"  请求失败（{error}），{wait} 秒后重试（第 {attempt}/{attempts - 1} 次）")
            time.sleep(wait)
    raise AssertionError("unreachable")


def arxiv_metadata(ids: list[str]) -> dict[str, dict]:
    url = f"https://export.arxiv.org/api/query?id_list={','.join(ids)}&max_results={len(ids)}"
    feed = ET.fromstring(fetch(url))
    found = {}
    for entry in feed.findall("a:entry", ATOM):
        raw_id = entry.findtext("a:id", "", ATOM)  # http://arxiv.org/abs/2304.11477v4
        match = re.search(r"abs/([0-9.]+)", raw_id)
        if not match:
            continue
        authors = [a.findtext("a:name", "", ATOM) for a in entry.findall("a:author", ATOM)]
        found[match.group(1)] = {
            "title": " ".join(entry.findtext("a:title", "", ATOM).split()),
            "authors": authors,
            "year": entry.findtext("a:published", "", ATOM)[:4],
        }
    return found


def short_authors(authors: list[str]) -> str:
    if not authors:
        return "?"
    family = authors[0].split()[-1]
    return family if len(authors) == 1 else f"{family} et al."


def main() -> int:
    print(f"向 arXiv 核对 {len(PAPERS)} 篇论文的标题……")
    metadata = arxiv_metadata([paper[1] for paper in PAPERS])

    rows: dict[str, list[str]] = {tier: [] for tier in TIERS}
    problems = []
    counters = {tier: 0 for tier in TIERS}
    for tier, arxiv_id, keyword, slug, venue, why in PAPERS:
        counters[tier] += 1
        label = f"{tier}{counters[tier]}"
        info = metadata.get(arxiv_id)
        if info is None:
            problems.append(f"{label} {arxiv_id}: arXiv 上查不到")
            continue
        if keyword.lower() not in info["title"].lower():
            problems.append(f"{label} {arxiv_id}: 标题对不上，期望含 '{keyword}'，实际是 '{info['title']}'")
            continue

        target = HERE / f"{label}-{slug}-{arxiv_id}.pdf"
        if target.exists() and target.stat().st_size > 10_000:
            status = "已存在"
        else:
            time.sleep(3)
            data = fetch(f"https://arxiv.org/pdf/{arxiv_id}", timeout=180)
            if not data.startswith(b"%PDF"):
                problems.append(f"{label} {arxiv_id}: 下载到的不是 PDF")
                continue
            target.write_bytes(data)
            status = f"已下载 {len(data) / 1e6:.1f} MB"
        print(f"  {label}  {status:<14} {info['title'][:70]}")

        rows[tier].append(
            f"| {label} | [{info['title']}](https://arxiv.org/abs/{arxiv_id}) | "
            f"{short_authors(info['authors'])} | {venue} | `{target.name}` | {why} |"
        )

    lines = [
        "# 阅读清单", "",
        "由 `python3 papers/fetch.py` 生成；标题和作者来自 arXiv 官方接口。PDF 不纳入 git，换机器后重新运行脚本即可。",
        "发表出处一栏是人工填写的，引用前请以论文首页或 ACL Anthology / 会议官网为准。", "",
    ]
    for tier, heading in TIERS.items():
        lines += [f"## {tier}. {heading}", "",
                  "| 编号 | 论文 | 作者 | 出处 | 文件 | 为什么读、读什么 |", "|---|---|---|---|---|---|",
                  *rows[tier], ""]
    (HERE / "README.md").write_text("\n".join(lines), encoding="utf-8")

    if problems:
        print("\n以下条目有问题，未下载：")
        for problem in problems:
            print("  -", problem)
    print(f"\n完成：{sum(len(r) for r in rows.values())} / {len(PAPERS)} 篇就绪；清单见 papers/README.md")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
