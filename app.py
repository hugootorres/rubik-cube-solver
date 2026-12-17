"""
Rubik's Cube Solver — Flask Application
========================================
Entry point. Serves the UI and exposes two API endpoints:
  POST /api/validate  — validates the cube state string
  POST /api/solve     — solves and returns the move sequence
"""

import logging
from flask import Flask, render_template, request, jsonify
import solver  # local module: validation + kociemba wrapper

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)


def _read_cube() -> str:
    """The "cube" string of the JSON body, or "" (which fails validation)."""
    data = request.get_json(force=True, silent=True)
    cube = data.get("cube") if isinstance(data, dict) else None
    return cube if isinstance(cube, str) else ""


@app.route("/")
def index():
    """Serve the single-page UI."""
    return render_template("index.html")


@app.route("/api/validate", methods=["POST"])
def validate():
    """
    Validate a cube state.

    Expected JSON body:
        { "cube": "<54-char kociemba string>" }

    Returns:
        { "valid": true } or { "valid": false, "error": "..." }
    """
    ok, error = solver.validate_cube(_read_cube())
    if ok:
        logger.info("validate: valid cube")
        return jsonify({"valid": True})
    logger.info("validate: invalid — %s", error)
    return jsonify({"valid": False, "error": error})


@app.route("/api/solve", methods=["POST"])
def solve():
    """
    Solve a cube state.

    Expected JSON body:
        { "cube": "<54-char kociemba string>" }

    Returns:
        { "solution": ["R", "U'", "F2", ...] }
        or { "error": "..." }
    """
    cube_string = _read_cube()
    ok, error = solver.validate_cube(cube_string)
    if not ok:
        logger.info("solve: validation failed — %s", error)
        return jsonify({"error": error}), 400

    moves, error = solver.solve_cube(cube_string)
    if error:
        logger.error("solve: solver error — %s", error)
        return jsonify({"error": error}), 400

    logger.info("solve: solution found (%d moves)", len(moves))
    return jsonify({"solution": moves})


if __name__ == "__main__":
    print("=" * 50)
    print("  Rubik's Cube Solver")
    print("  Open http://localhost:5000 in your browser")
    print("=" * 50)
    app.run(debug=False, port=5000)
