import unittest

from docode.pddl import parse_domain, parse_problem
from docode.simulate import parse_actions, relaxed_reachable, run_plan
from docode.verify import invariant_violations

# Planetarium's blocksworld and floor-tile, cut down to what the tests touch.
BLOCKS = """(define (domain blocksworld) (:requirements :strips)
  (:predicates (clear ?x) (on-table ?x) (arm-empty) (holding ?x) (on ?x ?y))
  (:action pickup :parameters (?ob) :precondition (and (clear ?ob) (on-table ?ob) (arm-empty))
    :effect (and (holding ?ob) (not (clear ?ob)) (not (on-table ?ob)) (not (arm-empty))))
  (:action stack :parameters (?ob ?underob) :precondition (and (clear ?underob) (holding ?ob))
    :effect (and (arm-empty) (clear ?ob) (on ?ob ?underob) (not (clear ?underob)) (not (holding ?ob)))))"""
TILES = """(define (domain floor-tile) (:requirements :typing) (:types robot tile color - object)
  (:predicates (robot-at ?r - robot ?x - tile) (up ?x - tile ?y - tile) (right ?x - tile ?y - tile)
    (painted ?x - tile ?c - color) (robot-has ?r - robot ?c - color) (available-color ?c - color))
  (:action change-color :parameters (?r - robot ?c - color ?c2 - color)
    :precondition (and (robot-has ?r ?c) (available-color ?c2))
    :effect (and (not (robot-has ?r ?c)) (robot-has ?r ?c2)))
  (:action paint-up :parameters (?r - robot ?y - tile ?x - tile ?c - color)
    :precondition (and (robot-has ?r ?c) (robot-at ?r ?x) (up ?y ?x)) :effect (painted ?y ?c)))"""


def problem(objects: str, init: str, goal: str, domain: str = "blocksworld"):
    return parse_problem(f"(define (problem p) (:domain {domain}) (:objects {objects}) "
                         f"(:init {init}) (:goal (and {goal})))")


class SimulateTests(unittest.TestCase):
    def setUp(self):
        self.actions = parse_actions(BLOCKS)
        self.start = problem("a b", "(on-table a) (on-table b) (clear a) (clear b) (arm-empty)", "(on a b)")

    def test_a_good_plan_reaches_the_goal(self):
        self.assertEqual(run_plan(self.actions, self.start, [("pickup", "a"), ("stack", "a", "b")]), (True, ""))

    def test_what_goes_wrong_is_reported(self):
        ok, why = run_plan(self.actions, self.start, [("stack", "a", "b")])
        self.assertFalse(ok)
        self.assertIn("precondition of (stack a b)", why)
        self.assertEqual(run_plan(self.actions, self.start, [("pickup", "a")]),
                         (False, "the plan ends without reaching the goal"))
        self.assertIn("no action 'fly'", run_plan(self.actions, self.start, [("fly", "a")])[1])

    def test_relaxed_reachability_proves_a_missing_colour_unreachable(self):
        domain, actions = parse_domain(TILES), parse_actions(TILES)
        objects = "r - robot t1 t2 - tile red blue - color"
        base = "(robot-at r t1) (up t2 t1) (robot-has r red)"
        self.assertTrue(relaxed_reachable(domain, actions, problem(objects, base, "(painted t2 red)", "floor-tile")))
        self.assertFalse(relaxed_reachable(domain, actions, problem(objects, base, "(painted t2 blue)", "floor-tile")))
        self.assertTrue(relaxed_reachable(domain, actions, problem(
            objects, base + " (available-color blue)", "(painted t2 blue)", "floor-tile")))
        self.assertFalse(relaxed_reachable(domain, actions, problem(objects, base, "(painted t1 red)", "floor-tile")))


class InvariantTests(unittest.TestCase):
    def violations(self, objects, init, goal="", domain="blocksworld"):
        return invariant_violations(domain, problem(objects, init, goal, domain))

    def test_a_possible_world_has_none(self):
        self.assertEqual(self.violations("a b", "(on a b) (on-table b) (clear a) (arm-empty)", "(on b a)"), [])
        self.assertEqual(self.violations(
            "r1 r2 b1 g1", "(room r1) (room r2) (ball b1) (gripper g1) (at-robby r1) (at b1 r1) (free g1)",
            "(at b1 r2)", "gripper"), [])

    def test_blocksworld(self):
        cases = {
            "(on-table a) (on a b) (on-table b) (clear a) (arm-empty)": "two places at once",
            "(on-table b) (clear b) (arm-empty)": "a is nowhere",
            "(on a c) (on b c) (on-table c) (clear a) (clear b) (arm-empty)": "two blocks are on c",
            "(on a b) (on b a) (arm-empty)": "loop",
            "(holding a) (on-table b) (clear b) (arm-empty)": "(arm-empty) and (holding a)",
            "(on a b) (on-table b) (clear a) (clear b) (arm-empty)": "(clear b) but something is on it",
        }
        for init, expected in cases.items():
            with self.subTest(init=init):
                self.assertTrue(any(expected in v for v in self.violations("a b c" if " c" in init else "a b", init)),
                                self.violations("a b c" if " c" in init else "a b", init))

    def test_the_goal_is_partial_but_must_be_possible(self):
        start = "(on-table a) (on-table b) (clear a) (clear b) (arm-empty)"
        self.assertEqual(self.violations("a b", start, "(on a b)"), [])  # silent about b's position
        self.assertTrue(any(v.startswith("goal:") for v in self.violations("a b", start, "(on a b) (on b a)")))

    def test_gripper(self):
        base = "(room r1) (room r2) (ball b1) (gripper g1) (at-robby r1) "
        cases = {"(at b1 r1) (at b1 r2) (free g1)": "two locations",
                 "(carry b1 g1) (free g1)": "free and carries",
                 "(at b1 r1) (free g1) (at-robby r2)": "2 rooms",
                 "(at b1 r1) (free g1) (room b1)": "typed twice"}
        for init, expected in cases.items():
            with self.subTest(init=init):
                found = self.violations("r1 r2 b1 g1", base + init, domain="gripper")
                self.assertTrue(any(expected in v for v in found), found)

    def test_floor_tile(self):
        objects = "r - robot t1 t2 - tile red blue - color"
        cases = {"(robot-at r t1) (robot-has r red) (robot-has r blue)": "2 colors",
                 "(robot-at r t1) (robot-has r red) (painted t1 red) (painted t1 blue)": "painted 2 colors",
                 "(robot-at r t1) (robot-has r red) (up t1 t2) (up t2 t1)": "together"}
        for init, expected in cases.items():
            with self.subTest(init=init):
                found = self.violations(objects, init, domain="floor-tile")
                self.assertTrue(any(expected in v for v in found), found)

    def test_a_domain_that_only_shares_the_name_gets_no_opinion(self):
        from .helpers import load
        classic, _ = load("blocksworld")  # ontable / handempty, not on-table / arm-empty
        self.assertEqual(invariant_violations(classic, problem("a", "(ontable a) (clear a) (handempty)", "")), [])
        self.assertTrue(invariant_violations(parse_domain(BLOCKS), problem("a", "(clear a)", "")))


class DescriptionTests(unittest.TestCase):
    """docode.verify.description_mismatches on floor-tile's template."""

    TEXT = ("You have 2 robots, 2 colors, and 4 unpainted tiles arranged in a grid with 2 rows and 2 columns. "
            "The first robot is at the top-left corner, and has the first color. The second robot is at the "
            "bottom-left corner, and has the second color. All colors are available.\nYour goal is ...")
    OBJECTS = "color1 color2 - color robot1 robot2 - robot tile1 tile2 tile3 tile4 - tile"
    # tile1 tile2 / tile3 tile4, row by row: (right y x) y right of x, (up y x) y above x
    GRID = "(right tile2 tile1) (right tile4 tile3) (up tile1 tile3) (up tile2 tile4)"
    ROBOTS = "(robot-at robot1 tile1) (robot-has robot1 color1) (robot-at robot2 tile3) (robot-has robot2 color2)"
    COLORS = "(available-color color1) (available-color color2)"

    def found(self, init: str, objects: str = OBJECTS, text: str = TEXT):
        from docode.verify import description_mismatches
        return description_mismatches("floor-tile", problem(objects, init, "(painted tile1 color1)", "floor-tile"), text)

    def test_the_described_world_passes(self):
        self.assertEqual(self.found(f"{self.COLORS} {self.GRID} {self.ROBOTS}"), [])

    def test_a_renamed_world_passes(self):
        # mirrored left to right, robots and colors renamed: Planetarium's isomorphism accepts it, so must we
        mirrored = "(right tile1 tile2) (right tile3 tile4) (up tile1 tile3) (up tile2 tile4)"
        robots = "(robot-at robot2 tile2) (robot-has robot2 color2) (robot-at robot1 tile4) (robot-has robot1 color1)"
        self.assertEqual(self.found(f"{self.COLORS} {mirrored} {robots}"), [])

    def test_what_contradicts_the_description_is_reported(self):
        cases = {
            "missing edge": (self.GRID.replace(" (up tile2 tile4)", ""), "without (up tile2 tile4)"),
            "right written backwards": (self.GRID.replace("(right tile2 tile1) (right tile4 tile3)",
                                                          "(right tile1 tile2) (right tile3 tile4)"),
                                        "puts robots at"),
            "a row, not a square": ("(right tile2 tile1) (right tile3 tile2) (right tile4 tile3)", "1 x 4"),
            "tiles cut apart": ("(right tile2 tile1) (right tile4 tile3)", "not one connected grid"),
            "contradictory facts": (self.GRID + " (right tile3 tile2)", "two places"),
        }
        for name, (grid, expected) in cases.items():
            with self.subTest(name):
                found = self.found(f"{self.COLORS} {grid} {self.ROBOTS}")
                self.assertTrue(any(expected in m for m in found), found)

    def test_colors_and_counts(self):
        same = self.ROBOTS.replace("(robot-has robot2 color2)", "(robot-has robot2 color1)")
        self.assertTrue(any("same color" in m for m in self.found(f"{self.COLORS} {self.GRID} {same}")))
        self.assertTrue(any("available" in m for m in self.found(f"(available-color color1) {self.GRID} {self.ROBOTS}")))
        self.assertTrue(any("unpainted" in m for m in self.found(f"{self.COLORS} {self.GRID} {self.ROBOTS} (painted tile1 color1)")))
        extra = self.OBJECTS.replace("tile4 -", "tile4 tile5 -")
        self.assertTrue(any("5" in m and "tiles" in m for m in self.found(f"{self.COLORS} {self.GRID} {self.ROBOTS}", extra)))

    def test_other_domains_and_other_wording_get_no_opinion(self):
        from docode.verify import description_mismatches
        blocks = problem("a", "(on-table a) (clear a) (arm-empty)", "")
        self.assertEqual(description_mismatches("blocksworld", blocks, self.TEXT), [])
        self.assertEqual(self.found(f"{self.COLORS} (right tile2 tile1) {self.ROBOTS}", text="Some free text."), [])
