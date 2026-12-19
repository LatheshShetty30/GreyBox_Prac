"""Shared helpers and constants for the offline greybox tools.

Used by validate_spec.py and preview_2d.py (plain Python, not UE).
build_greybox.py runs inside UE5 and is deliberately self-contained.
Keep the metric defaults here in sync with docs/design-rules.md.
"""
import json
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ACTIVE_MAP_FILE = Path(__file__).resolve().parent / "active_map.txt"

BLOCK_TYPES = {"floor", "platform", "ramp", "wall", "cover", "ceiling", "mechanic"}
ZONE_KINDS = {"site", "plant", "spawn_atk", "spawn_def", "area"}
TEAMS = {"atk", "def", "neutral"}
RISE_DIRS = {"+x", "-x", "+y", "-y"}

# Metric defaults (docs/design-rules.md)
DEFAULT_RUN_SPEED = 675.0      # cm/s
COVER_HEIGHTS = (100, 160, 200)
COVER_TOLERANCE = 10
MIN_WALL_HEIGHT = 400
MAX_RAMP_DEG = 35.0
GRID = 50

# Preview colours
TYPE_COLORS = {
    "floor": "#c9c9c9",
    "platform": "#9fb0c0",
    "ramp": "#9cc0a8",
    "wall": "#343a40",
    "cover": "#c8a165",
    "ceiling": "#4c566a",
    "mechanic": "#f08c00",
}
ZONE_COLORS = {
    "site": "#e03131",
    "plant": "#c2255c",
    "spawn_atk": "#d9480f",
    "spawn_def": "#1971c2",
    "area": "#5c5f66",
}
TEAM_COLORS = {"atk": "#d9480f", "def": "#1971c2", "neutral": "#495057"}


def resolve_spec_path(arg=None):
    """Spec path from CLI arg, else from active_map.txt (relative to repo root)."""
    if arg:
        return Path(arg).resolve()
    rel = ACTIVE_MAP_FILE.read_text(encoding="utf-8").strip()
    return (REPO_ROOT / rel).resolve()


def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_speed(spec):
    return float(spec.get("run_speed", DEFAULT_RUN_SPEED))


def point3(p):
    return (float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 0.0)


def route_length(points):
    pts = [point3(p) for p in points]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def ramp_run_and_rise(block):
    """(horizontal run, vertical rise) of a ramp block."""
    x1, y1, x2, y2 = block["rect"]
    z0, z1 = block["z"]
    axis = block.get("rise", "+x")[1]
    run = (x2 - x1) if axis == "x" else (y2 - y1)
    return run, z1 - z0


def ramp_angle_deg(block):
    run, rise = ramp_run_and_rise(block)
    return math.degrees(math.atan2(rise, run)) if run > 0 else 90.0
