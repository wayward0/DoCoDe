"""Every number in the paper, recomputed from the stored runs (CPU, standard library only).

    python3 paper/recompute.py          # print the report that main.tex was written from

Reads experiments/runs/*/{results,verify}.json and experiments/agent/*/episodes.jsonl. Nothing
is typed in by hand here; if a run is rescored, run this again and compare with main.tex.
"""

from __future__ import annotations

import json
import random
import sys
from functools import lru_cache
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from docode.data import garbled, load_subset  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.pddl import iter_atoms, parse_problem  # noqa: E402
from effect_sizes import paired_difference  # noqa: E402

RUNS, AGENT = ROOT / "experiments/runs", ROOT / "experiments/agent"
INTACT = {t["id"] for t in load_subset("floor-tile") if not garbled(t)}


def mcnemar(fixed: int, broken: int) -> float:
    n = fixed + broken
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(fixed, broken) + 1)) / 2 ** n) if n else 1.0


@lru_cache(None)
def results(run: str) -> dict[str, dict[int, dict]]:
    by: dict[str, dict[int, dict]] = {}
    for r in json.loads((RUNS / run / "results.json").read_text()):
        by.setdefault(r["level"], {})[r["task_id"]] = r
    return by


@lru_cache(None)
def episodes(name: str) -> dict[int, dict]:
    return {e["task_id"]: e for e in map(json.loads, (AGENT / name / "episodes.jsonl").open())}


def facts(text):
    """(initial state, goal) of a problem file; None if it cannot be read."""
    try:
        p = parse_problem(extract_pddl(text) or text)
    except Exception:  # noqa: BLE001
        return None
    return frozenset(p.init), str(sorted(map(str, iter_atoms(p.goal))))


def count(run, level, key="equiv", keep=None):
    rows = results(run).get(level)
    return None if rows is None else sum(bool(r[key]) for t, r in rows.items() if keep is None or t in keep)


def versus(run, new, old="L0", keep=None, other=None):
    a, b = results(run)[new], results(other or run)[old]
    ids = [t for t in a if keep is None or t in keep]
    f, g = sum(a[t]["equiv"] > b[t]["equiv"] for t in ids), sum(a[t]["equiv"] < b[t]["equiv"] for t in ids)
    return f"+{f}/-{g} p={mcnemar(f, g):.2g}"


def effect(run, level, keep=None):
    a, b = results(run)[level], results(run)["L0"]
    pairs = [(a[t]["equiv"], b[t]["equiv"]) for t in a if keep is None or t in keep]
    cell = (sum(x and y for x, y in pairs), sum(x and not y for x, y in pairs),
            sum(y and not x for x, y in pairs), sum(not x and not y for x, y in pairs))
    return "{:+.0f} [{:+.1f}, {:+.1f}]".format(*(100 * v for v in paired_difference(*cell)))


# Errors some level rules out. Truncated outputs are excluded: no level prevents them.
def addressable(run):
    wrong = [r for r in results(run)["L0"].values() if not r["equiv"]]
    return sum((not r["conform"]) and not r["truncated"] for r in wrong), len(wrong)


def ladder(title, runs):
    print(f"\n## {title}")
    for name, run in runs:
        res = results(run)
        a, w = addressable(run)
        print(f"{name:24s} addr {a}/{w} | " + " | ".join(
            f"{l}: conf {count(run, l, 'conform')} eq {count(run, l)} tr {count(run, l, 'truncated')}"
            + ("" if l == "L0" else f" ({versus(run, l)})") for l in res))


def main() -> int:
    q = "Qwen2.5-{}-Instruct-k4"
    ladder("September ladder, blocksworld + gripper", [(s, q.format(s)) for s in ("0.5B", "1.5B", "3B", "7B")]
           + [("Qwen3-4B", "Qwen3-4B-k4-gw"), ("27B", "Qwen3.8-27B-FP8-k4-gw"), ("27B thinking", "Qwen3.8-27B-FP8-k4-gw-think"),
              ("4B thinking", "Qwen3-4B-k4-gw-think")])
    ladder("September ladder, floor-tile (all 100)", [(s, q.format(s) + "-floor-tile") for s in ("3B", "7B")]
           + [("Qwen3-4B", "Qwen3-4B-k4-floor-tile-gw"), ("27B", "Qwen3.8-27B-FP8-k4-floor-tile-gw")])
    ladder("December repeats", [(r.name, r.name) for r in sorted(RUNS.glob("*20261214*")) if "postprocessed" not in r.name])
    ladder("Post-processed", [(r.name, r.name) for r in sorted(RUNS.glob("*postprocessed"))])

    print("\n## Grammar prompting against hard constraint (L2 vs GP)")
    for run in sorted(p.name for p in RUNS.glob("*-gp-r?")):
        line = f"{run}: L2 vs GP {versus(run, 'L2', 'GP')}; GP vs L0 {versus(run, 'GP')}"
        if "floor-tile" in run:
            line += f" | intact: {[count(run, l, keep=INTACT) for l in ('L0', 'GP', 'L2')]} L2 vs GP {versus(run, 'L2', 'GP', INTACT)}"
        post = run + "-postprocessed"
        if (RUNS / post).exists():
            lv = [l for l in results(post)]
            line += f" | post {[(l, count(post, l, 'conform'), count(post, l)) for l in lv]}"
            if "PPp" in lv:
                line += f" L2 vs L0+paren {versus(run, 'L2', 'PPp', other=post)}"
            if "GP+PPp" in lv:
                line += f" L2 vs GP+paren {versus(run, 'L2', 'GP+PPp', other=post)}"
        print(line)

    print("\n## Paired effects (L2, L3 minus L0), 95% Newcombe")
    for name, run, keep in [("3B", q.format("3B"), None), ("7B", q.format("7B"), None), ("4B", "Qwen3-4B-k4-gw", None),
                            ("27B", "Qwen3.8-27B-FP8-k4-gw", None), ("3B ft", q.format("3B") + "-floor-tile", INTACT),
                            ("7B ft", q.format("7B") + "-floor-tile", INTACT), ("4B ft", "Qwen3-4B-k4-floor-tile-gw", INTACT),
                            ("27B ft", "Qwen3.8-27B-FP8-k4-floor-tile-gw", INTACT)]:
        print(f"{name:8s} L2 {effect(run, 'L2', keep)}  L3 {effect(run, 'L3', keep)}")

    # The 600 pairs reuse 150 tasks across models, so resample tasks, not pairs.
    eight = [(q.format("3B"), None), (q.format("7B"), None), ("Qwen3-4B-k4-gw", None), ("Qwen3.8-27B-FP8-k4-gw", None)]
    eight += [(r + "-floor-tile" if "Qwen2.5" in r else r.replace("-gw", "-floor-tile-gw"), INTACT) for r, _ in eight]
    qwen4 = [(p.name, None) for p in sorted(RUNS.glob("Qwen4-35B-A3B-k4-gw-*"))]
    for title, group, level in (("eight settings", eight, "L2"), ("eight settings", eight, "L3"), ("Qwen4, all runs", qwen4, "L2")):
        diffs: dict[int, list[int]] = {}
        for run, keep in group:
            for t, r in results(run)[level].items():
                if keep is None or t in keep:
                    diffs.setdefault(t, []).append(bool(r["equiv"]) - bool(results(run)["L0"][t]["equiv"]))
        ids, rng, means = list(diffs), random.Random(0), []
        for _ in range(10000):
            draw = [diffs[rng.choice(ids)] for _ in ids]
            means.append(100 * sum(map(sum, draw)) / sum(map(len, draw)))
        means.sort()
        n = sum(map(len, diffs.values()))
        print(f"{title} {level}: n={n} over {len(ids)} tasks, mean {100 * sum(map(sum, diffs.values())) / n:+.1f},"
              f" task bootstrap [{means[249]:+.1f}, {means[9749]:+.1f}]")

    print("\n## Verifier recall on wrong-but-conforming L0 answers; false alarms on right ones")
    for p in sorted(RUNS.glob("*/verify.json")):
        rows = json.loads(p.read_text())
        for level in dict.fromkeys(r["level"] for r in rows):
            if level not in ("L0", "L4", "L4p"):
                continue
            for tag, keep in (("", None), (" intact", INTACT)) if "floor-tile" in p.parent.name else (("", None),):
                rs = [r for r in rows if r["level"] == level and (keep is None or r["task_id"] in keep)]
                wrong, right = [r for r in rs if not r["equiv"] and r["conform"]], [r for r in rs if r["equiv"]]
                inv = lambda r: bool(r["violations"])
                sol = lambda r: r["solvable"] is False
                des = lambda r: bool(r.get("mismatches"))
                n = lambda f, g: sum(map(f, g))
                print(f"{p.parent.name + tag:52s} {level:3s} wrong&conform {len(wrong):3d}: inv {n(inv, wrong)} unsolv {n(sol, wrong)}"
                      f" state {n(lambda r: inv(r) or sol(r), wrong)} descr {n(des, wrong)} any {n(lambda r: inv(r) or sol(r) or des(r), wrong)}"
                      f" | false alarms {n(lambda r: inv(r) or sol(r) or des(r), right)}/{len(right)}")

    print("\n## Replanning from the gold translation (tasks with a hidden fact)")
    for p in sorted(AGENT.glob("*goldstart*")):
        es = [e for e in episodes(p.name).values() if e.get("hidden")]
        per = {d: sum(e["success"] for e in es if e["domain"] == d) for d in ("blocksworld", "gripper")}
        print(f"{p.name:64s} n={len(es)} recovered {sum(e['success'] for e in es)} {per}")
    for a in ("Qwen4-35B-A3B", "GLM-4-9B-0414", "Qwen3-4B", "Qwen2.5-3B-Instruct"):
        for r in ("r1", "r2"):
            full, atoms, free = (episodes(f"{a}-goldstart{x}-20261214{r}") for x in ("", "-feedback-atoms", "-revise-nogrammar"))
            ids = [t for t, e in full.items() if e.get("hidden")]
            cmp = lambda x, y: (lambda f, g: f"+{f}/-{g} p={mcnemar(f, g):.2g}")(
                sum(x[t]["success"] > y[t]["success"] for t in ids), sum(x[t]["success"] < y[t]["success"] for t in ids))
            print(f"  {a} {r}: observation vs condition {cmp(full, atoms)}; grammar vs none {cmp(full, free)}")

    print("\n## End to end, gate against no gate")
    for m, modes in (("Qwen4-35B-A3B", ("native", "prompted")), ("GLM-4-9B-0414", ("prompted",))):
        for ft in ("", "-floor-tile"):
            for mode in modes:
                for tag in (("",) if m.startswith("Qwen4") and mode == "native" else ()) + ("-20261214r1", "-20261214r2"):
                    a, b = episodes(m + ft + tag), episodes(f"{m}{ft}-gate-{mode}{tag}")
                    flagged = {t for t in b if str(b[t]["rounds"][0].get("gate", "")).startswith("flagged")}
                    out = []
                    for ids in (set(a), flagged, set(a) - flagged):
                        f, g = sum(b[t]["success"] > a[t]["success"] for t in ids), sum(b[t]["success"] < a[t]["success"] for t in ids)
                        out.append(f"n={len(ids)} {sum(a[t]['success'] for t in ids)}->{sum(b[t]['success'] for t in ids)} +{f}/-{g} p={mcnemar(f, g):.2g}")
                    tok = [round(sum(e["tokens"] for e in x.values()) / len(x)) for x in (a, b)]
                    print(f"{m + ft + tag} {mode}: all {out[0]} | flagged {out[1]} | rest {out[2]} | tokens {tok}")
    print("\n## Rewrites that hand back the :init they were shown")
    for p in sorted(AGENT.glob("*goldstart*")):
        n = same = moved = 0
        for e in episodes(p.name).values():
            for r in e["rounds"] if e.get("hidden") else ():
                if r["kind"] != "translate" and r.get("previous") and r.get("problem"):
                    old, new_ = facts(r["previous"]), facts(r["problem"])
                    n, same = n + 1, same + (new_ is not None and old is not None and old[0] == new_[0])
                    moved += new_ is not None and old is not None and old[1] != new_[1]
        print(f"{p.name:64s} {same}/{n} = {100 * same / n:.0f}%  goal changed {moved}")

    print("\n## Offline gate: L0, then the reasoned answer for flagged tasks only")
    gates = [("Qwen2.5-3B-Instruct-k4", "L4"), ("Qwen2.5-7B-Instruct-k4", "L4"), ("Qwen3-4B-k4-gw", "L4p"), ("Qwen3-4B-k4-gw", "L4"),
             ("Qwen3.8-27B-FP8-k4-gw", "L4p"), ("Qwen3.8-27B-FP8-k4-gw", "L4")]
    gates += [(f"Qwen2.5-{s}-Instruct-k4-gw-20261214-rep-r{i}", "L4p") for s in ("3B", "7B") for i in (1, 2)]
    ft = [("Qwen2.5-3B-Instruct-k4-floor-tile", "L4"), ("Qwen2.5-7B-Instruct-k4-floor-tile", "L4"),
          ("Qwen3-4B-k4-floor-tile-gw", "L4p"), ("Qwen3-4B-k4-floor-tile-gw", "L4"),
          ("Qwen3.8-27B-FP8-k4-floor-tile-gw", "L4p"), ("Qwen3.8-27B-FP8-k4-floor-tile-gw", "L4")]
    ft += [(f"Qwen2.5-{s}-Instruct-k4-floor-tile-gw-20261214-rep-r{i}", "L4p") for s in ("3B", "7B") for i in (1, 2)]
    gates += [("Qwen4-35B-A3B-k4-gw-20261208", "L4p"), ("Qwen4-35B-A3B-k4-gw-20261208", "L4")]
    gates += [(f"GLM-4-9B-0414-k4-gw-20261214-gp-r{i}", "L4p") for i in (1, 2)]
    ft += [("Qwen4-35B-A3B-k4-floor-tile-gw-20261208", "L4")]
    ft += [(f"GLM-4-9B-0414-k4-floor-tile-gw-20261214-gp-r{i}", "L4p") for i in (1, 2)]
    for run, level in gates + ft:
        res, keep = results(run), INTACT if "floor-tile" in run else None
        ver = {r["task_id"]: r for r in json.loads((RUNS / run / "verify.json").read_text()) if r["level"] == "L0"}
        ids = [t for t in res["L0"] if keep is None or t in keep]
        flag = {t for t in ids if t not in ver or not res["L0"][t]["conform"] or ver[t]["violations"]
                or ver[t]["solvable"] is False or ver[t].get("mismatches")}
        L, R = res["L0"], res[level]
        g = {t: (R if t in flag else L)[t]["equiv"] for t in ids}
        f, b = sum(g[t] > L[t]["equiv"] for t in ids), sum(g[t] < L[t]["equiv"] for t in ids)
        f2, b2 = sum(g[t] > R[t]["equiv"] for t in ids), sum(g[t] < R[t]["equiv"] for t in ids)
        tok = [sum(x) / len(ids) for x in ([L[t]["tokens"] for t in ids], [R[t]["tokens"] for t in ids],
                                           [L[t]["tokens"] + (R[t]["tokens"] if t in flag else 0) for t in ids])]
        print(f"{run:52s} {level:3s} n={len(ids)} flagged {len(flag)} (right {sum(L[t]['equiv'] for t in flag)}) L0 {sum(L[t]['equiv'] for t in ids)}"
              f" always {sum(R[t]['equiv'] for t in ids)} gate {sum(g.values())} vs L0 +{f}/-{b} p={mcnemar(f, b):.2g}"
              f" vs always +{f2}/-{b2} p={mcnemar(f2, b2):.2g} tokens {[round(x) for x in tok]}")

    print("\n## Where the constraint sits relative to reasoning (27B)")
    t, d = "Qwen3.8-27B-FP8-k4-gw-think", "Qwen3.8-27B-FP8-k4-gw"
    print("thinking, unconstrained", count(t, "L0"), "| one constrained pass", count(t, "L2"), versus(t, "L2"),
          "| two stages", count(t, "L3"), versus(t, "L3"), "| answer only (L4)", count(d, "L4"), versus(d, "L4", "L0", other=t),
          "| conform", [count(t, l, "conform") for l in ("L0", "L2", "L3")], count(d, "L4", "conform"))

    print("\n## Feedback repair of wrong translations, no new information")
    for p in sorted(RUNS.glob("*repair*")):
        if (p / "results.json").exists():
            res = results(p.name)
            print(p.name, {l: (count(p.name, l, "conform"), count(p.name, l), versus(p.name, l) if "L0" in res else "") for l in res})

    print("\n## Naive split: object lists that swallow the next section")
    for run in ("Qwen2.5-3B-Instruct-k4-floor-tile", "Qwen2.5-7B-Instruct-k4-floor-tile", q.format("3B"), q.format("7B")):
        gens = [json.loads(l) for l in (RUNS / run / "generations.jsonl").open()]
        out = [g.get("text") or g.get("output") or "" for g in gens if g["level"] == "L3n"]
        runaway = {t for t, r in results(run)["L3n"].items() if r["truncated"]}
        names = [o.split("(:objects", 1)[-1].split(")", 1)[0].split() for o in out]
        print(run, "outputs", len(out), "truncated", len(runaway), "with an object named init:", sum("init" in n for n in names), "|", out[0][:230].replace("\n", " / "))

    total = [0, 0]
    for p in RUNS.glob("*/verify.json"):
        for r in json.loads(p.read_text()):
            if r["equiv"]:
                total[0] += 1
                total[1] += bool(r["violations"]) or r["solvable"] is False or bool(r.get("mismatches"))
    print(f"\n## Equivalent answers checked over all runs and levels: {total[0]}, flagged: {total[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
