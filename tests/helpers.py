from __future__ import annotations

import contextlib
import copy
import importlib
import importlib.util
import io
import sys
import types
from pathlib import Path
from unittest import mock

from docode.grammar import body_grammar, header_grammar, objects_from_header
from docode.pddl import Domain, Problem, parse_domain, parse_problem
from docode.serialize import body_text, header_text

DOMAINS = Path(__file__).resolve().parent.parent / "data" / "domains"


def load(domain_name: str) -> tuple[Domain, Problem]:
    folder = DOMAINS / domain_name
    domain = parse_domain((folder / "domain.pddl").read_text())
    problem = parse_problem((folder / "example_problem.pddl").read_text())
    return domain, problem


def mutated(problem: Problem, **changes) -> Problem:
    clone = copy.deepcopy(problem)
    for attribute, value in changes.items():
        setattr(clone, attribute, value)
    return clone


def l3_accepts(domain: Domain, problem: Problem) -> bool:
    """Run the two-stage L3 protocol on a problem's canonical text."""
    header = header_text(problem, domain)
    if not header_grammar(domain).accepts(header):
        return False
    objects = objects_from_header(header)
    return body_grammar(domain, objects).accepts(body_text(problem))


def run_gpu_script(script_name: str, backend_class, argv: tuple[str, ...] = ()) -> tuple[int, str]:
    """Run ``scripts/<script_name>`` with ``backend_class`` standing in for vLLM."""
    root = DOMAINS.parent.parent
    real = importlib.import_module("docode.backends.vllm_backend")
    fake_module = types.ModuleType("docode.backends.vllm_backend")
    fake_module.Generation = real.Generation
    fake_module.VllmBackend = backend_class

    spec = importlib.util.spec_from_file_location(script_name.removesuffix(".py"), root / "scripts" / script_name)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)

    output = io.StringIO()
    patches = [mock.patch.dict(sys.modules, {"docode.backends.vllm_backend": fake_module}),
               mock.patch.object(sys, "argv", [script_name, *argv]),
               mock.patch("pathlib.Path.write_text", lambda *a, **k: 0),
               contextlib.redirect_stdout(output)]
    if hasattr(script, "report_environment"):
        patches.append(mock.patch.object(script, "report_environment", lambda: None))
    with contextlib.ExitStack() as stack:
        for patch in patches:
            stack.enter_context(patch)
        code = script.main()
    return code, output.getvalue()
