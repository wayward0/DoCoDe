"""Probe an OpenAI-compatible LLM gateway: which models, and does it honour grammars?

    python3 scripts/gateway_check.py            # standard library only, no GPU needed

Reads the endpoint and key from the environment variables OPENAI_BASE_URL and
OPENAI_API_KEY; if your platform injects them under other names, pass those
names with --base-url-var / --key-var. The key is never printed.

Question it answers: if the gateway passes a grammar through to its inference
engine, the large hosted model can be run at constraint levels L1-L3 for free;
if not, it is only usable as an unconstrained (L0) reference.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.extract import extract_pddl  # noqa: E402
from docode.grammar import domain_problem_grammar  # noqa: E402
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402


def call(base_url: str, key: str, path: str, body: dict | None = None, timeout: int = 600):
    request = urllib.request.Request(
        base_url.rstrip("/") + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode(errors="replace")[:500]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", help="default: the first chat-looking model the gateway lists")
    args = parser.parse_args()

    base_url, key = os.environ.get(args.base_url_var), os.environ.get(args.key_var)
    if not base_url or not key:
        print(f"Set {args.base_url_var} and {args.key_var} first.")
        return 2

    status, models = call(base_url, key, "/models")
    if status != 200:
        print("GET /models failed:", status, models)
        return 1
    names = [m["id"] for m in models.get("data", [])]
    print("models:", ", ".join(names))
    skip = ("embed", "rerank", "ocr", "asr", "funasr")
    model = args.model or next((n for n in names if not any(s in n.lower() for s in skip)), None)
    if model is None:
        print("no chat model found; pass --model")
        return 1
    print("using:", model)

    spec = json.loads((ROOT / "data/smoke/blocksworld_tasks.json").read_text())
    folder = ROOT / "data/domains" / spec["domain"]
    domain_text = (folder / "domain.pddl").read_text()
    domain = parse_domain(domain_text)
    example = parse_problem((folder / spec["example"]["problem_file"]).read_text())
    task = spec["tasks"][1]
    messages = build_messages(domain_text, domain, spec["example"]["description"], example, task["description"])
    grammar = domain_problem_grammar(domain)
    gbnf = grammar.to_gbnf(comments=False)

    # The same request three ways. A grammar that is honoured yields a reply inside
    # the grammar's language; one that is ignored usually comes back fenced or chatty.
    variants = {
        "plain (no grammar)": {},
        "structured_outputs.grammar": {"structured_outputs": {"grammar": gbnf}},
        "guided_grammar": {"guided_grammar": gbnf},
    }
    for label, extra in variants.items():
        body = {"model": model, "messages": messages, "temperature": 0, "max_tokens": 512, **extra}
        status, reply = call(base_url, key, "/chat/completions", body)
        print(f"\n--- {label}: HTTP {status}")
        if status != 200:
            print(reply)
            continue
        text = reply["choices"][0]["message"].get("content") or ""
        print(f"in the L2 grammar: {grammar.accepts(text)} | contains PDDL: {extract_pddl(text) is not None}")
        print(text[:600])
        reasoning = (reply["choices"][0]["message"].get("reasoning_content")
                     or reply["choices"][0]["message"].get("reasoning") or "")
        if reasoning:
            print(f"(the model also returned {len(reasoning)} characters of separate reasoning)")

    # Decisive test: a grammar whose only sentences are strings no model writes unprompted.
    # If the reply matches, the grammar reached the inference engine; nothing else explains it.
    print("\n=== decisive test: grammar forces 'GRAMMAR-OK-' + three digits ===")
    forcing = 'root ::= "GRAMMAR-OK-" [0-9] [0-9] [0-9]\n'
    hello = [{"role": "user", "content": "Say hello."}]
    for label, extra in {"structured_outputs.grammar": {"structured_outputs": {"grammar": forcing}},
                         "guided_grammar": {"guided_grammar": forcing}}.items():
        status, reply = call(base_url, key, "/chat/completions",
                             {"model": model, "messages": hello, "temperature": 0, "max_tokens": 64, **extra})
        text = reply["choices"][0]["message"].get("content") or "" if status == 200 else str(reply)
        honoured = status == 200 and re.fullmatch(r"GRAMMAR-OK-[0-9]{3}", text.strip()) is not None
        print(f"{label:<28} HTTP {status}  honoured: {honoured}  reply: {text.strip()[:60]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
