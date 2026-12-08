"""Plan steps and facts back into plain language: the "translate the plan into
executable actions" step of the course topic.

Templates, not a model: a sentence here is a fixed rewording of the PDDL it
stands for, so it can never say something the plan does not. Each template
names the action's parameters in the order the domain declares them. A domain
or action without a template falls back to a literal rendering, so a new
domain gets a readable (if plain) trace rather than an error.
"""

from __future__ import annotations

ACTIONS: dict[str, dict[str, str]] = {
    "blocksworld": {
        "pickup": "从桌上拿起积木 {0}",
        "putdown": "把手中的积木 {0} 放到桌上",
        "stack": "把手中的积木 {0} 叠到积木 {1} 上",
        "unstack": "把积木 {0} 从积木 {1} 上取下",
    },
    "gripper": {
        "move": "机器人从 {0} 移动到 {1}",
        "pick": "在 {1} 用夹爪 {2} 抓起球 {0}",
        "drop": "在 {1} 松开夹爪 {2}，放下球 {0}",
    },
    "floor-tile": {
        "change-color": "{0} 把颜料从 {1} 换成 {2}",
        "paint-up": "{0} 站在 {2} 上，把上方的 {1} 涂成 {3}",
        "paint-down": "{0} 站在 {2} 上，把下方的 {1} 涂成 {3}",
        "paint-right": "{0} 站在 {2} 上，把右侧的 {1} 涂成 {3}",
        "paint-left": "{0} 站在 {2} 上，把左侧的 {1} 涂成 {3}",
        "up": "{0} 从 {1} 向上移动到 {2}",
        "down": "{0} 从 {1} 向下移动到 {2}",
        "right": "{0} 从 {1} 向右移动到 {2}",
        "left": "{0} 从 {1} 向左移动到 {2}",
    },
}

FACTS: dict[str, dict[str, str]] = {
    "blocksworld": {
        "on": "{0} 在 {1} 上",
        "on-table": "{0} 在桌上",
        "clear": "{0} 上面是空的",
        "holding": "机械臂拿着 {0}",
        "arm-empty": "机械臂是空的",
    },
    "gripper": {
        "room": "{0} 是房间",
        "ball": "{0} 是球",
        "gripper": "{0} 是夹爪",
        "at-robby": "机器人在 {0}",
        "at": "{0} 在 {1}",
        "free": "夹爪 {0} 空闲",
        "carry": "夹爪 {1} 抓着 {0}",
    },
    "floor-tile": {
        "robot-at": "{0} 在 {1} 上",
        "up": "{0} 在 {1} 正上方",
        "right": "{0} 在 {1} 右侧",
        "painted": "{0} 已涂成 {1}",
        "robot-has": "{0} 拿着颜料 {1}",
        "available-color": "颜料 {0} 可用",
    },
}


def pddl(atom_or_step: tuple[str, ...]) -> str:
    return f"({' '.join(atom_or_step)})"


def say_action(domain: str, step: tuple[str, ...]) -> str:
    template = ACTIONS.get(domain, {}).get(step[0])
    if template is None or template.count("{") > len(step) - 1:
        return f"执行 {pddl(step)}"
    return template.format(*step[1:])


def say_fact(domain: str, atom: tuple[str, ...], true: bool = True) -> str:
    template = FACTS.get(domain, {}).get(atom[0])
    text = template.format(*atom[1:]) if template and template.count("{") <= len(atom) - 1 else pddl(atom)
    return text if true else f"并非「{text}」"
