"""Figures for the proposal (CPU; reads the results.json that evaluate_run.py writes).

    .venv-eval/bin/python scripts/make_figures.py

Writes experiments/figures/*.png. A size whose run is missing is left out, so
the script can simply be run again as runs arrive. Every number is read from
the scored runs; nothing is typed in by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from evaluate_run import TRUNCATED, addressable, mcnemar  # noqa: E402

RUNS = ROOT / "experiments/runs"
OUT = ROOT / "experiments/figures"

# Reference palette, light mode (validated: three slots pass all-pairs; aqua is
# under 3:1 on the surface, so every series is also direct-labelled and has its
# own marker shape).
SURFACE, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"

SIZES = [("0.5B", 0.5, "Qwen2.5-0.5B-Instruct-k4"), ("1.5B", 1.5, "Qwen2.5-1.5B-Instruct-k4"),
         ("3B", 3, "Qwen2.5-3B-Instruct-k4"), ("7B", 7, "Qwen2.5-7B-Instruct-k4"),
         ("27B*", 27, "Qwen3.8-27B-FP8-k4-gw")]
FOOT = "n = 100 道 Planetarium 题，4 个示例，贪心解码。*27B 为 Qwen3.8，其余为 Qwen2.5。"


def setup_font() -> None:
    for path in (Path.home() / ".fonts").glob("NotoSansCJK*.otf"):
        font_manager.fontManager.addfont(str(path))
    plt.rcParams.update({
        "font.family": "Noto Sans CJK SC", "axes.unicode_minus": False,
        "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE, "font.size": 11,
    })


def load(name: str) -> list[dict] | None:
    path = RUNS / name / "results.json"
    return json.loads(path.read_text()) if path.exists() else None


def level(results: list[dict], name: str) -> list[dict]:
    return [r for r in results if r["level"] == name]


def pct(rows: list[dict], key: str) -> float:
    return 100 * sum(bool(r[key]) for r in rows) / len(rows)


def paired(a: list[dict], b: list[dict]) -> tuple[int, int]:
    """(tasks b gets right and a does not, the reverse)."""
    right = {r["task_id"]: r["equiv"] for r in a}
    return (sum(r["equiv"] and not right[r["task_id"]] for r in b),
            sum(not r["equiv"] and right[r["task_id"]] for r in b))


def show_p(p: float) -> str:
    if p >= 0.01:
        return f"p = {p:.2f}"
    from math import floor, log10

    exponent = floor(log10(p))
    return rf"p = ${p / 10 ** exponent:.0f}\times10^{{{exponent}}}$"


def style(ax, grid_axis: str = "y") -> None:
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=AXIS, labelcolor=INK2, length=0, pad=6)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def size_axis(ax, present) -> None:
    ax.set_xscale("log")
    ax.set_xticks([x for _, x, _ in present], [label for label, _, _ in present])
    ax.minorticks_off()
    ax.set_xlim(0.38, 38)
    ax.set_xlabel("模型参数量", color=INK2)


def family(name: str) -> str:
    return name.split("-")[0]


def draw(ax, xs, ys, names, **kw) -> None:
    """A line within each model family, never across one: the jump from Qwen2.5 to
    Qwen3.8 is not a scaling step, and a line would say it is."""
    start = 0
    for end in range(1, len(xs) + 1):
        if end == len(xs) or family(names[end]) != family(names[start]):
            ax.plot(xs[start:end], ys[start:end], **kw)
            kw.pop("label", None)
            start = end


def family_divider(ax, present, top: float) -> None:
    names = [n for _, _, n in present]
    for i in range(1, len(names)):
        if family(names[i]) != family(names[i - 1]):
            x = (present[i - 1][1] * present[i][1]) ** 0.5
            ax.axvline(x, color=AXIS, linewidth=0.8, zorder=1)
            ax.text(x, top, f"{family(names[i - 1])}  ", ha="right", va="top", color=MUTED, fontsize=9)
            ax.text(x, top, f"  {family(names[i])}", ha="left", va="top", color=MUTED, fontsize=9)


def title(fig, main: str, sub: str) -> None:
    """Placed in inches from the top, so a taller figure does not open a gap under the title."""
    height = fig.get_figheight()
    fig.text(0.04, 1 - 0.18 / height, main, fontsize=15, color=INK, weight="bold", va="top")
    fig.text(0.04, 1 - 0.5 / height, sub, fontsize=10.5, color=INK2, va="top", linespacing=1.7)


def save(fig, name: str, foot: str = FOOT) -> None:
    fig.text(0.04, 0.13 / fig.get_figheight(), foot, fontsize=8.5, color=MUTED)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print("wrote", (OUT / name).relative_to(ROOT))


def fig_scale(runs: dict) -> None:
    """Addressable share shrinks to nothing; only reasoning moves the main metric."""
    present = [s for s in SIZES if runs.get(s[2])]
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"wspace": 0.28})
    fig.subplots_adjust(left=0.07, right=0.9, top=0.74, bottom=0.16)
    title(fig, "约束解码的目标在 7B 就已消失；先分析再作答只在 27B 上转正",
          "左：L0 的失败中，含有某个约束层级能按构造排除的错误的比例（写到长度上限的不算：约束也拦不住）。右：语义等价的比例。\n"
          "Qwen2.5 与 Qwen3.8 之间不连线：那一跳同时换了模型系列，不能读作规模效应。")

    xs = [x for _, x, _ in present]
    names = [n for _, _, n in present]
    share = []
    for _, _, name in present:
        failures = [r for r in level(runs[name], "L0") if not r["equiv"]]
        share.append(100 * sum(1 for r in failures if addressable(r)) / len(failures))
    style(left)
    size_axis(left, present)
    draw(left, xs, share, names, color=BLUE, linewidth=2, marker="o", markersize=7,
         markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=3)
    family_divider(left, present, 59)
    for i in (0, len(xs) - 1):
        left.annotate(f"{share[i]:.0f}%", (xs[i], share[i]), textcoords="offset points",
                      xytext=(0, 10), ha="center", color=INK, fontsize=11, weight="bold")
    left.set_ylim(-3, 60)
    left.set_ylabel("可被约束消除的失败 (%)", color=INK2)

    style(right)
    size_axis(right, present)
    series = [("L0 无约束", "L0", BLUE, "o"), ("L3 对象条件约束", "L3", ORANGE, "s"),
              ("L4 先分析，再约束作答", "L4", AQUA, "^")]
    for label, lvl, color, marker in series:
        # 27B has both: L4p is the same method as the small models; L4 is its own thinking mode.
        name_of = lambda n, lvl=lvl: "L4p" if (lvl == "L4" and n.startswith("Qwen3.8")) else lvl
        ys = [pct(level(runs[n], name_of(n)), "equiv") for _, _, n in present]
        draw(right, xs, ys, names, color=color, linewidth=2, marker=marker, markersize=7,
             markeredgecolor=SURFACE, markeredgewidth=1.5, label=label, zorder=3)
        right.annotate(f"{ys[-1]:.0f}", (xs[-1], ys[-1]), textcoords="offset points",
                       xytext=(9, 7 if lvl == "L3" else (-7 if lvl == "L0" else 0)),
                       color=INK, fontsize=10.5, va="center")
    big = runs.get("Qwen3.8-27B-FP8-k4-gw")
    if big:
        native = pct(level(big, "L4"), "equiv")
        right.plot([27], [native], marker="^", markersize=8, markerfacecolor=SURFACE,
                   markeredgecolor=AQUA, markeredgewidth=2, linestyle="none", zorder=4)
        right.annotate(f"{native:.0f}  原生思考", (27, native), textcoords="offset points",
                       xytext=(9, 0), color=INK, fontsize=10.5, va="center")
    right.set_ylim(-4, 104)
    family_divider(right, present, 103)
    right.set_ylabel("语义等价 (%)", color=INK2)
    legend = right.legend(loc="upper left", bbox_to_anchor=(0, 0.93), frameon=False, fontsize=10,
                          labelcolor=INK2)
    legend.set_zorder(5)
    save(fig, "fig1_scale.png")


def fig_placement(gw, think) -> None:
    """Where the constraint sits relative to the reasoning (27B)."""
    free = level(think, "L0")
    bars = [
        ("先推理，再单独约束作答 (L4)", level(gw, "L4"), BLUE),
        ("先推理，不约束", free, BLUE),
        ("先推理，单轮全程约束", level(think, "L2"), BLUE),
        ("不推理 (L0；L1–L3 为 " + "/".join(f"{pct(level(gw, l), 'equiv'):.0f}" for l in ("L1", "L2", "L3")) + ")",
         level(gw, "L0"), AXIS),
        ("先推理，两阶段约束 (L3)", level(think, "L3"), BLUE),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.9))
    fig.subplots_adjust(left=0.3, right=0.8, top=0.74, bottom=0.14)
    title(fig, "推理决定成败；两阶段约束把推理的收益全部吐了回去",
          "Qwen3.8-27B，思考模式与非思考模式。右侧：与「先推理，不约束」逐题配对（修复/打坏）的精确 McNemar 检验。")
    style(ax, grid_axis="x")
    ys = list(range(len(bars)))[::-1]
    for y, (label, rows, color) in zip(ys, bars):
        value = pct(rows, "equiv")
        ax.barh(y, value, height=0.5, color=color, zorder=3)
        ax.text(value + 1, y, f"{value:.0f}", va="center", color=INK, fontsize=11, weight="bold")
        if rows is not free and color == BLUE:
            fixed, broken = paired(free, rows)
            p = mcnemar(fixed, broken)
            verdict = f"+{fixed}/−{broken}，" + (show_p(p) if p < 0.05 else f"不显著 ({show_p(p)})")
            ax.text(108, y, verdict, va="center", color=INK2 if p < 0.05 else MUTED, fontsize=10)
    ax.set_yticks(ys, [b[0] for b in bars])
    ax.tick_params(axis="y", labelcolor=INK, labelsize=11)
    ax.set_xlim(0, 105)
    ax.set_xlabel("语义等价 (%)", color=INK2)
    ax.spines["left"].set_visible(False)
    save(fig, "fig2_placement.png")


def fig_split(runs: dict) -> None:
    """Finding A: where the grammar ends matters more than what it allows."""
    present = [s for s in SIZES if runs.get(s[2])]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.09, right=0.93, top=0.74, bottom=0.16)
    title(fig, "现象 A：语法在哪里结束，比它允许什么更要紧",
          "两种切分约束的内容完全相同，只差第一阶段的语法停在哪个字符。纵轴：写到长度上限仍未结束的输出。\n"
          "小模型在对齐切分下也会截断——那是它自己陷入循环（无约束时同样如此）；两线之差才是切分位置造成的。")
    style(ax)
    size_axis(ax, present)
    xs = [x for _, x, _ in present]
    names = [n for _, _, n in present]
    ends = []
    for label, lvl, color, marker in (("朴素切分：停在 (:objects …)", "L3n", ORANGE, "s"),
                                      ("对齐切分：多走到 (:init", "L3", BLUE, "o")):
        ys = [pct(level(runs[n], lvl), "truncated") for _, _, n in present]
        draw(ax, xs, ys, names, color=color, linewidth=2, marker=marker, markersize=7,
             markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=3)
        if lvl == "L3n":
            ax.annotate(label, (xs[0], ys[0]), textcoords="offset points", xytext=(10, 8),
                        color=INK, fontsize=10.5)
        else:  # under its own line, where the naive curve is far above
            ax.annotate(label, (xs[0], ys[0]), textcoords="offset points", xytext=(-4, -36),
                        color=INK, fontsize=10.5)
        ends.append(ys[-1])
    if abs(ends[0] - ends[1]) < 4:
        ax.annotate(f"两者均为 {ends[1]:.0f}%", (xs[-1], ends[1]), textcoords="offset points",
                    xytext=(-30, 12), color=INK, fontsize=10.5)
    else:
        for value, dy in zip(ends, (6, -6)):
            ax.annotate(f"{value:.0f}%", (xs[-1], value), textcoords="offset points",
                        xytext=(9, dy), color=INK, fontsize=10.5, va="center")
    ax.set_ylim(-4, 104)
    family_divider(ax, present, 103)
    ax.set_ylabel("失控截断 (%)", color=INK2)
    save(fig, "fig3_split.png")


def fig_cost(gw, think, critique) -> None:
    """What each intervention buys per token (27B)."""
    points = [
        ("L0 无约束", level(gw, "L0"), (-14, -18)),
        ("L1–L3 约束解码", level(gw, "L2"), (-10, 10)),
        ("自查修复 (critique)", level(critique, "repair"), (8, -15)),
        ("L4p 提示式分析 + 约束", level(gw, "L4p"), (-60, 11)),
        ("思考，不约束", level(think, "L0"), (-88, 4)),
        ("L4 原生思考 + 约束", level(gw, "L4"), (-40, 11)),
        ("思考，单轮约束", level(think, "L2"), (8, -12)),
        ("思考，两阶段约束", level(think, "L3"), (-55, -18)),
    ]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.09, right=0.95, top=0.78, bottom=0.17)
    title(fig, "代价：约束和修复几乎免费但无效；推理有效但贵",
          "Qwen3.8-27B。横轴为每题平均生成 token（含思考与分析，对数刻度）。")
    style(ax, grid_axis="both")
    for label, rows, offset in points:
        x = sum(r["tokens"] for r in rows) / len(rows)
        y = pct(rows, "equiv")
        ax.plot([x], [y], marker="o", markersize=8, color=BLUE, markeredgecolor=SURFACE,
                markeredgewidth=1.5, linestyle="none", zorder=3)
        ax.annotate(label, (x, y), textcoords="offset points", xytext=offset, color=INK, fontsize=10)
    ax.set_xscale("log")
    ax.set_xticks([200, 500, 1000, 2000, 4000], ["200", "500", "1000", "2000", "4000"])
    ax.minorticks_off()
    ax.set_xlim(170, 5200)
    ax.set_ylim(60, 101)
    ax.set_xlabel("每题 token（对数刻度）", color=INK2)
    ax.set_ylabel("语义等价 (%)", color=INK2)
    save(fig, "fig4_cost.png")


def fig_errors(runs: dict) -> None:
    """What the L0 outputs are, size by size."""
    present = [s for s in SIZES if runs.get(s[2])]
    # Stacked in palette-slot order, which is what the colour check validated for neighbours.
    parts = {"正确": [], "含可被约束消除的错误": [], "仅语义错误（约束无能为力）": [],
             "写到长度上限（约束也拦不住）": []}
    for _, _, name in present:
        rows = level(runs[name], "L0")
        wrong = [r for r in rows if not r["equiv"]]
        share = lambda test: 100 * sum(1 for r in wrong if test(r)) / len(rows)
        parts["正确"].append(pct(rows, "equiv"))
        parts["含可被约束消除的错误"].append(share(addressable))
        parts["仅语义错误（约束无能为力）"].append(share(lambda r: not r["kinds"]))
        parts["写到长度上限（约束也拦不住）"].append(share(lambda r: TRUNCATED in r["kinds"]))
    colors = dict(zip(parts, (BLUE, ORANGE, AQUA, YELLOW)))

    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.08, right=0.68, top=0.78, bottom=0.17)
    title(fig, "无约束输出（L0）的构成：约束能管的部分一直很小，到 7B 归零",
          "每根柱是 100 个输出。橙色：含有某个约束层级能按构造排除的错误。黄色：写到长度上限——加了约束的层级截断得一样多。")
    style(ax)
    xs = list(range(len(present)))
    bottom = [0.0] * len(present)
    for name, values in parts.items():
        ax.bar(xs, values, bottom=bottom, width=0.58, color=colors[name], label=name,
               edgecolor=SURFACE, linewidth=2, zorder=3)
        for x, b, v in zip(xs, bottom, values):
            if v >= 8:
                ax.text(x, b + v / 2, f"{v:.0f}", ha="center", va="center",
                        color="white" if colors[name] in (BLUE, ORANGE) else INK, fontsize=10.5, weight="bold")
        bottom = [b + v for b, v in zip(bottom, values)]
    ax.set_xticks(xs, [label for label, _, _ in present])
    ax.set_ylim(0, 100)
    ax.set_ylabel("占全部输出 (%)", color=INK2)
    ax.set_xlabel("模型参数量", color=INK2)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="center left", bbox_to_anchor=(1.02, 0.5),
              frameon=False, fontsize=10.5, labelcolor=INK2)
    save(fig, "fig5_errors.png")


def fig_reasoning() -> None:
    """Does working the task out first help? Same tasks, each model against its own L0."""
    rows = [  # label, run, prompted level, native level
        ("Qwen2.5-3B", "Qwen2.5-3B-Instruct-k4", "L4", None),
        ("Qwen2.5-7B", "Qwen2.5-7B-Instruct-k4", "L4", None),
        ("Qwen3-4B", "Qwen3-4B-k4-gw", "L4p", "L4"),
        ("Qwen3.8-27B", "Qwen3.8-27B-FP8-k4-gw", "L4p", "L4"),
    ]
    rows = [r for r in rows if load(r[1])]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    fig.subplots_adjust(left=0.13, right=0.66, top=0.72, bottom=0.16)
    title(fig, "先推理再作答：换代能抬高起点，但推理的收益只在 27B 上出现",
          "每行是一个模型，灰点为不推理直接作答（L0）；答案都在同一语法下写出。右侧：与该模型 L0 逐题配对的精确 McNemar 检验。\n"
          "Qwen2.5 没有思考模式，只能用提示式分析；Qwen3-4B 与 27B 同属 Qwen3 系、同样有思考开关，尺寸却与 Qwen2.5-3B/7B 相当。")
    style(ax, grid_axis="x")
    ys = list(range(len(rows)))[::-1]
    for y, (label, run, prompted, native) in zip(ys, rows):
        results = load(run)
        base = level(results, "L0")
        points = [(pct(base, "equiv"), MUTED, "o", "L0")]
        notes = []
        for name, lvl, color, marker in (("提示式", prompted, BLUE, "s"), ("原生思考", native, ORANGE, "D")):
            if lvl is None:
                continue
            rows_l = level(results, lvl)
            points.append((pct(rows_l, "equiv"), color, marker, name))
            fixed, broken = paired(base, rows_l)
            notes.append(f"{name} {pct(rows_l, 'equiv'):.0f}：+{fixed}/−{broken}，{show_p(mcnemar(fixed, broken))}")
        low, high = min(v for v, *_ in points), max(v for v, *_ in points)
        ax.plot([low, high], [y, y], color=AXIS, linewidth=2, zorder=2)
        for value, color, marker, _ in points:
            ax.plot([value], [y], marker=marker, markersize=9, color=color, markeredgecolor=SURFACE,
                    markeredgewidth=1.5, linestyle="none", zorder=3)
        ax.annotate(f"{points[0][0]:.0f}", (points[0][0], y), textcoords="offset points", xytext=(0, 9),
                    ha="center", color=INK2, fontsize=9.5)
        ax.text(103, y, "\n".join(notes), va="center", color=INK2, fontsize=9.5, linespacing=1.5)
    ax.set_yticks(ys, [r[0] for r in rows])
    ax.tick_params(axis="y", labelcolor=INK, labelsize=11)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel("语义等价 (%)", color=INK2)
    handles = [plt.Line2D([], [], marker=m, color=c, markersize=8, linestyle="none", markeredgecolor=SURFACE)
               for m, c in (("o", MUTED), ("s", BLUE), ("D", ORANGE))]
    ax.legend(handles, ["不推理 (L0)", "提示式分析后作答", "原生思考后作答"], loc="lower center",
              bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=10, labelcolor=INK2)
    save(fig, "fig6_reasoning.png", "n = 100 道 Planetarium 题，4 个示例，贪心解码。思考预算 8192 token。")


def fig_gated() -> None:
    """Think only when the verifier objects (experiments/gated_reasoning.json)."""
    path = ROOT / "experiments/gated_reasoning.json"
    if not path.exists():
        return
    rows = json.loads(path.read_text())
    names = {"prompted": "提示式", "native": "原生思考"}
    labels = [f"{r['model'].replace(' floor-tile', '')} · {names[r['reasoning']]}"
              + (" · +描述核对" if r.get("verifier") == "state+description" else "")
              + ("  (floor-tile)" if "floor-tile" in r["model"] else "") for r in rows]
    fig, (acc, cost) = plt.subplots(1, 2, figsize=(12, 3.2 + 0.52 * len(rows)), sharey=True,
                                    gridspec_kw={"wspace": 0.08})
    height = fig.get_figheight()
    fig.subplots_adjust(left=0.33, right=0.97, top=1 - 1.65 / height, bottom=1.05 / height)
    title(fig, "验证器门控推理：只在世界不可能时才思考",
          "先直接作答（L0），交给不看标准答案的符号验证器；只有它报错的题才改用「先推理再作答」。\n"
          "左：语义等价；右：每题平均生成 token（对数刻度）。门控从不替换正确答案：验证器对正确答案零误报。\n"
          "「+描述核对」：再加一项读任务描述（不读答案）的检查，核对网格形状与机器人位置。")
    ys = list(range(len(rows)))[::-1]
    series = (("L0", "直接作答 (L0)", MUTED, "o"), ("always", "每题都推理", BLUE, "s"), ("gated", "验证器门控", ORANGE, "D"))
    for ax, key in ((acc, "equiv"), (cost, "tokens")):
        style(ax, grid_axis="x")
        for y, row in zip(ys, rows):
            values = [row[key][k] for k, *_ in series]
            ax.plot([min(values), max(values)], [y, y], color=AXIS, linewidth=2, zorder=2)
            for (k, _, color, marker), v in zip(series, values):
                # "always" is hollow and larger, so it still shows where gating lands on the same value
                hollow = k == "always"
                ax.plot([v], [y], marker=marker, markersize=13 if hollow else 9,
                        markerfacecolor=SURFACE if hollow else color, color=color,
                        markeredgecolor=color if hollow else SURFACE, markeredgewidth=2 if hollow else 1.5,
                        linestyle="none", zorder=3 if hollow else 4)
            gated = row[key]["gated"]
            ax.annotate(f"{gated:.0f}", (gated, y), textcoords="offset points", xytext=(0, 9), ha="center",
                        color=INK, fontsize=9.5, weight="bold")
        ax.spines["left"].set_visible(False)
    acc.set_xlim(0, 100)
    acc.set_xlabel("语义等价 (%)", color=INK2)
    cost.set_xscale("log")
    cost.set_xticks([200, 500, 1000, 2000, 5000], ["200", "500", "1000", "2000", "5000"])
    cost.minorticks_off()
    cost.set_xlim(140, 9000)
    # a rule between the domains, the floor-tile rows below it
    split = [y for y, row in zip(ys, rows) if "floor-tile" in row["model"]]
    if split and len(split) < len(rows):
        for ax in (acc, cost):
            ax.axhline(max(split) + 0.5, color=AXIS, linewidth=0.8, zorder=1)
    cost.set_xlabel("每题 token（对数刻度）", color=INK2)
    acc.set_yticks(ys, labels)
    acc.tick_params(axis="y", labelcolor=INK, labelsize=10.5)
    acc.set_ylim(-0.6, len(rows) - 0.4)
    handles = [plt.Line2D([], [], marker=m, color=c, markersize=10 if k == "always" else 8, linestyle="none",
                          markerfacecolor=SURFACE if k == "always" else c,
                          markeredgecolor=c if k == "always" else SURFACE, markeredgewidth=2 if k == "always" else 1)
               for k, _, c, m in series]
    acc.legend(handles, [name for _, name, *_ in series], loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3,
               frameon=False, fontsize=10, labelcolor=INK2)
    save(fig, "fig7_gated.png", "blocksworld + gripper 100 题；floor-tile 行只含描述完好的 50 题"
         "（另 50 题的机器人位置在 Planetarium 的描述里缺失）。4 个示例，贪心解码；由已有运行组合而成。")


def main() -> int:
    setup_font()
    runs = {name: load(name) for _, _, name in SIZES}
    missing = [label for label, _, name in SIZES if runs[name] is None]
    if missing:
        print("not yet scored, left out:", ", ".join(missing))
    gw, think = runs["Qwen3.8-27B-FP8-k4-gw"], load("Qwen3.8-27B-FP8-k4-gw-think")
    critique = load("Qwen3.8-27B-FP8-k4-gw-repair-critique")
    fig_scale(runs)
    fig_split(runs)
    fig_errors(runs)
    fig_reasoning()
    fig_gated()
    if gw and think:
        fig_placement(gw, think)
        if critique:
            fig_cost(gw, think, critique)
    return 0


if __name__ == "__main__":
    sys.exit(main())
