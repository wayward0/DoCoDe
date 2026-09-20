#!/usr/bin/env bash
# Build Fast Downward under tools/downward/ so docode.solver can answer
# "does this problem have a plan at all?".
#
#     bash scripts/setup_planner.sh
#
# Needs git, cmake, make and a C++17 compiler. Nothing else in the project
# depends on it: without a planner every solvability check returns None and
# the pipeline runs unchanged.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p tools

if [ ! -d tools/downward ]; then
    echo "== cloning Fast Downward"
    git clone --depth 1 https://github.com/aibasel/downward.git tools/downward
fi

echo "== building (a few minutes)"
cd tools/downward
python3 build.py release

echo
echo "== check"
cd ../..
python3 - <<'PY'
import sys
sys.path.insert(0, ".")
from docode.solver import find_planner, solvable

print("planner:", find_planner())
domain = open("data/planetarium/domains/blocksworld.pddl").read()
reachable = """(define (problem t) (:domain blocksworld)
  (:objects b1 b2) (:init (arm-empty) (on-table b1) (on-table b2) (clear b1) (clear b2))
  (:goal (and (on b1 b2))))"""
# Same objects, same predicates, every rule of the domain obeyed - and no plan:
# b1 cannot be on b2 while b2 is on b1. A grammar cannot see this; a planner can.
impossible = reachable.replace("(and (on b1 b2))", "(and (on b1 b2) (on b2 b1))")
print("reachable goal  ->", solvable(domain, reachable))
print("impossible goal ->", solvable(domain, impossible))
PY
