"""
Tests for solver.py — run with: pytest test_solver.py -v
"""

import re
from pathlib import Path

import pytest
import solver
from app import app

# Kociemba solved state: 9 of each face letter in URFDLB order (54 chars)
SOLVED = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"

# A valid scrambled cube (verified solvable)
SCRAMBLED = "DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD"


# ---------------------------------------------------------------------------
# validate_cube — happy path
# ---------------------------------------------------------------------------

def test_valid_solved_cube():
    ok, err = solver.validate_cube(SOLVED)
    assert ok is True
    assert err == ""


def test_valid_scrambled_cube():
    ok, err = solver.validate_cube(SCRAMBLED)
    assert ok is True
    assert err == ""


# ---------------------------------------------------------------------------
# validate_cube — length errors
# ---------------------------------------------------------------------------

def test_too_short():
    ok, err = solver.validate_cube("UUUUUUUUU")
    assert ok is False
    assert "54" in err


def test_too_long():
    ok, err = solver.validate_cube(SOLVED + "U")
    assert ok is False
    assert "55" in err or "54" in err


def test_empty_string():
    ok, err = solver.validate_cube("")
    assert ok is False
    assert "54" in err


# ---------------------------------------------------------------------------
# validate_cube — invalid characters
# ---------------------------------------------------------------------------

def test_invalid_character():
    bad = SOLVED[:10] + "X" + SOLVED[11:]
    ok, err = solver.validate_cube(bad)
    assert ok is False
    assert "X" in err


def test_lowercase_rejected():
    bad = SOLVED[:5] + "u" + SOLVED[6:]
    ok, err = solver.validate_cube(bad)
    assert ok is False


# ---------------------------------------------------------------------------
# validate_cube — sticker count errors
# ---------------------------------------------------------------------------

def test_wrong_face_count():
    # Replace one U with an extra R — U has 8, R has 10
    bad = SOLVED.replace("U", "R", 1)
    ok, err = solver.validate_cube(bad)
    assert ok is False
    assert "9" in err  # error mentions the expected count


# ---------------------------------------------------------------------------
# validate_cube — center sticker errors
# ---------------------------------------------------------------------------

def test_wrong_center():
    # Center of U face is position 4; swap it with R's center (pos 13)
    lst = list(SOLVED)
    lst[4], lst[13] = lst[13], lst[4]
    bad = "".join(lst)
    ok, err = solver.validate_cube(bad)
    assert ok is False
    assert "enter" in err  # "Center" appears in the message


# ---------------------------------------------------------------------------
# validate_cube — physically impossible cube
# ---------------------------------------------------------------------------

def test_impossible_cube():
    # Swap two adjacent edge stickers — looks valid by count/centers but
    # is physically impossible (parity violation)
    lst = list(SOLVED)
    lst[1], lst[10] = lst[10], lst[1]  # swap U-top-mid with R-top-left
    bad = "".join(lst)
    ok, err = solver.validate_cube(bad)
    assert ok is False
    assert "impossible" in err.lower() or "invalid" in err.lower() or "physically" in err.lower()


def test_impossible_corners():
    # U/D stickers swapped on corners: kociemba accepts it, but no real cube looks like this
    bad = "DDDUUUUUUFBBRRRFBBRRRFFBRRRDDDDDDUUUFFBLLLFFBLLLFBBLLL"
    ok, err = solver.validate_cube(bad)
    assert ok is False
    assert "impossible" in err


# ---------------------------------------------------------------------------
# Examples shown in the UI
# ---------------------------------------------------------------------------

HTML = (Path(__file__).parent / "templates" / "index.html").read_text(encoding="utf-8")
EXAMPLES = re.findall(r'label: "(.+?)",\s*state: "(\w+)"', HTML)


def test_examples_found():
    assert len(EXAMPLES) == 11


@pytest.mark.parametrize("label,state", EXAMPLES)
def test_example_is_real_and_label_is_right(label, state):
    assert solver.validate_cube(state) == (True, "")
    moves, _ = solver.solve_cube(state)
    assert len(moves) == int(re.search(r"(\d+) move", label).group(1))


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("body", ["[]", "null", "not json", '{"cube": 5}', "{}"])
def test_api_bad_body_gets_json_error(body):
    resp = app.test_client().post("/api/solve", data=body)
    assert resp.status_code == 400
    assert resp.json["error"]


def test_api_solves():
    resp = app.test_client().post("/api/solve", json={"cube": SCRAMBLED})
    assert resp.status_code == 200
    assert resp.json["solution"]


# ---------------------------------------------------------------------------
# solve_cube — basic cases
# ---------------------------------------------------------------------------

def test_solve_already_solved():
    moves, err = solver.solve_cube(SOLVED)
    assert err == ""
    assert moves == []


def test_solve_returns_moves():
    moves, err = solver.solve_cube(SCRAMBLED)
    assert err == ""
    assert isinstance(moves, list)
    assert len(moves) > 0


def test_solve_moves_are_strings():
    moves, _ = solver.solve_cube(SCRAMBLED)
    for m in moves:
        assert isinstance(m, str)
        assert len(m) >= 1


def test_solve_moves_valid_notation():
    """Every move should be a face letter optionally followed by ' or 2."""
    moves, _ = solver.solve_cube(SCRAMBLED)
    pattern = re.compile(r"^[URFDLB][2']?$")
    for m in moves:
        assert pattern.match(m), f"Unexpected move notation: {m!r}"
