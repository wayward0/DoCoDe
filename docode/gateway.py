"""One chat completion against an OpenAI-compatible gateway; standard library only.

Shared by scripts/run_gateway.py and scripts/run_repair.py so that both speak
to the model in exactly the same way, and a quirk found in one is fixed for
both.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request


class GatewayError(RuntimeError):
    pass


# What the servers that answered called themselves (vLLM's system_fingerprint). The
# requested model name proves nothing: on 2026-12-08 the gateway served Qwen4-35B-A3B
# under the name Qwen3.8-27B-FP8 as well. Runners write this set into meta.json, so a
# changed deployment at least leaves a mark. It is not proof of identity either.
FINGERPRINTS: set[str] = set()


def credentials(base_url_var: str, key_var: str) -> tuple[str, str]:
    base_url, key = os.environ.get(base_url_var), os.environ.get(key_var)
    if not base_url or not key:
        raise GatewayError(f"set {base_url_var} and {key_var} first")
    return base_url, key


def pick_model(base_url: str, key: str) -> str:
    """The first model the gateway lists that looks like a chat model."""
    listing = urllib.request.Request(base_url.rstrip("/") + "/models",
                                     headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(listing, timeout=60) as response:
        names = [m["id"] for m in json.loads(response.read()).get("data", [])]
    skip = ("embed", "rerank", "ocr", "asr", "funasr")
    model = next((n for n in names if not any(s in n.lower() for s in skip)), None)
    if model is None:
        raise GatewayError("the gateway lists no chat model; pass --model")
    return model


def complete(base_url: str, key: str, body: dict, timeout: int = 600,
             attempts: int = 4) -> tuple[str, int, str, str]:
    """Returns (text, completion tokens, finish reason, reasoning).

    A reasoning model spends completion tokens on thought that the gateway keeps
    out of the reply, so the visible answer can be empty while the budget is spent.
    """
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                reply = json.loads(response.read())
            choice = reply["choices"][0]
            message = choice["message"]
            if reply.get("system_fingerprint"):
                FINGERPRINTS.add(str(reply["system_fingerprint"]))
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:300]
            if error.code < 500 or attempt == attempts:
                raise GatewayError(f"HTTP {error.code}: {detail}") from None
        except OSError as error:  # connection trouble, timeouts
            if attempt == attempts:
                raise GatewayError(str(error)) from None
        except (ValueError, KeyError, IndexError, TypeError) as error:
            # a 200 that is not the JSON we asked for: a proxy's HTML page, an error object
            if attempt == attempts:
                raise GatewayError(f"malformed reply: {type(error).__name__}: {error}") from None
        else:
            # vLLM renamed reasoning_content to reasoning; gateways in front of an older
            # vLLM still send the old name. Reading only one of them silently loses the thought.
            return (message.get("content") or "",
                    (reply.get("usage") or {}).get("completion_tokens", 0),
                    choice.get("finish_reason") or "stop",
                    message.get("reasoning_content") or message.get("reasoning") or "")
        time.sleep(5 * attempt)
    raise AssertionError("unreachable")
