"""Paired comparison of run_agent.py with and without the gate.

    .venv-eval/bin/python scripts/compare_gate.py MODEL native|prompted [TAG ...]

TAG is the suffix of the run directories, e.g. -20261214r1. A task counts as flagged when the
gated run flagged it; the other run translated it afresh, so it may not have been wrong there.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.evaluate_run import mcnemar
from docode.data import all_tasks
T=all_tasks()
def L(n): return {e["task_id"]:e for e in map(json.loads,open(f"experiments/agent/{n}/episodes.jsonl"))}
def go(m,mode,tags):
  for ft in("","-floor-tile"):
    for tag in tags:
      a,b=L(f"{m}{ft}{tag}"),L(f"{m}{ft}-gate-{mode}{tag}")
      fl={t for t in b if str(b[t]["rounds"][0].get("gate","")).startswith("flagged")}
      def show(nm,ids):
        if not ids: return
        f=sum(b[t]["success"]>a[t]["success"] for t in ids);g=sum(b[t]["success"]<a[t]["success"] for t in ids)
        print(f"  {nm:22s} n={len(ids):3d} {sum(a[t]['success'] for t in ids)} -> {sum(b[t]['success'] for t in ids)}  +{f}/-{g} p={mcnemar(f,g):.2g}")
      print(m+ft+tag,"tokens",sum(e["tokens"] for e in a.values())//len(a),"->",sum(e["tokens"] for e in b.values())//len(b),"errors",sum("error" in e for e in [*a.values(),*b.values()]))
      show("all",list(a)); show("flagged",[t for t in a if t in fl]); show("not flagged",[t for t in a if t not in fl])
      same=lambda t:a[t]["rounds"][0]["problem"]==b[t]["rounds"][0]["problem"]
      print("   flagged tasks whose first translation was identical in both arms:",sum(same(t) for t in fl),"of",len(fl))
      if not ft:
        for d in("blocksworld","gripper"):
          for c in(0,1): show(f"{d} {'abstract' if c else 'explicit'}",[t for t in a if T[t]["domain"]==d and T[t]["init_is_abstract"]==c])
if __name__=="__main__": go(sys.argv[1],sys.argv[2],sys.argv[3:])
