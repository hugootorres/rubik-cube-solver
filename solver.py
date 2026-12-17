"""
solver.py — Cube Validation & Solving Logic
============================================
Separates all cube logic from the web layer.

Cube string format (kociemba / URFDLB notation):
  - 54 characters total
  - Order: U(0-8) R(9-17) F(18-26) D(27-35) L(36-44) B(45-53)
  - Each position uses the face letter of its color:
      U = White (Up face)
      R = Red   (Right face)
      F = Green (Front face)
      D = Yellow(Down face)
      L = Orange(Left face)
      B = Blue  (Back face)
  - Centers (positions 4,13,22,31,40,49) are fixed and define colors.

Standard orientation assumed:
  White on top, Green facing you.
"""

import kociemba
from collections import Counter

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Valid face letters in kociemba notation
FACES = ("U", "R", "F", "D", "L", "B")

# Center sticker positions for each face
CENTERS = {
    "U": 4,
    "R": 13,
    "F": 22,
    "D": 31,
    "L": 40,
    "B": 49,
}

SOLVED = "".join(face * 9 for face in FACES)

# Corner sticker positions, each read clockwise from its U/D sticker
CORNERS = (
    (8, 9, 20), (6, 18, 38), (0, 36, 47), (2, 45, 11),
    (29, 26, 15), (27, 44, 24), (33, 53, 42), (35, 17, 51),
)

# Human-readable color names (for error messages)
FACE_TO_COLOR = {
    "U": "White",
    "R": "Red",
    "F": "Green",
    "D": "Yellow",
    "L": "Orange",
    "B": "Blue",
}


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _corner_pieces(cube_string: str) -> list[str]:
    """The 8 corners as clockwise color triples, ignoring position and twist."""
    pieces = ["".join(cube_string[i] for i in corner) for corner in CORNERS]
    return sorted(min(p[i:] + p[:i] for i in range(3)) for p in pieces)


def validate_cube(cube_string: str) -> tuple[bool, str]:
    """
    Validate a 54-character kociemba cube string.

    Returns:
        (True, "")          — if valid
        (False, error_msg)  — if invalid, with a human-readable reason
    """
    # 1. Length check
    if len(cube_string) != 54:
        return False, f"Cube string must be 54 characters, got {len(cube_string)}."

    # 2. Valid characters only
    invalid_chars = set(cube_string) - set(FACES)
    if invalid_chars:
        return False, f"Invalid characters in cube string: {invalid_chars}."

    # 3. Exactly 9 of each face letter
    counts = Counter(cube_string)
    for face in FACES:
        n = counts.get(face, 0)
        if n != 9:
            color = FACE_TO_COLOR[face]
            return False, (
                f"{color} ({face}) must appear exactly 9 times, "
                f"but found {n}."
            )

    # 4. Fixed centers must match their face letter
    for face, pos in CENTERS.items():
        if cube_string[pos] != face:
            actual = cube_string[pos]
            expected_color = FACE_TO_COLOR[face]
            actual_color = FACE_TO_COLOR.get(actual, actual)
            return False, (
                f"Center of {expected_color} face must be {expected_color}, "
                f"but found {actual_color}. "
                f"Centers cannot be changed — make sure you set the correct "
                f"center color for each face."
            )

    # 5. All 8 real corners must exist. kociemba never reads a corner's U/D sticker,
    #    so without this it "solves" impossible cubes and the steps end unsolved.
    impossible = (
        "This cube state is physically impossible. "
        "Check for swapped edges, flipped corners, or misplaced pieces."
    )
    if _corner_pieces(cube_string) != _corner_pieces(SOLVED):
        return False, impossible

    # 6. Let kociemba check the rest (edges, parity, permutation)
    try:
        kociemba.solve(cube_string)
    except Exception:
        return False, impossible

    return True, ""


# ---------------------------------------------------------------------------
# Solving
# ---------------------------------------------------------------------------

def solve_cube(cube_string: str) -> tuple[list[str], str]:
    """
    Solve the cube using the kociemba two-phase algorithm.

    Returns:
        (moves_list, "")        — on success; moves_list is e.g. ["R", "U'", "F2"]
        ([], error_message)     — on failure
    """
    if cube_string == SOLVED:
        return [], ""  # kociemba would return 13 pointless moves

    try:
        solution_str = kociemba.solve(cube_string)
    except Exception as e:
        return [], f"Solver failed: {e}"

    return solution_str.split(), ""
