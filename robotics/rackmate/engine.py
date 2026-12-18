"""RackMate inventory, planar-arm kinematics and safe simulation."""
import math
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = os.getenv("RACKMATE_DB", "rackmate.db")
LINK_1_MM, LINK_2_MM = 160.0, 140.0
BIN_COORDINATES = {
    "ram": (220.0, 35.0), "ssd": (215.0, -45.0),
    "cpu": (185.0, 105.0), "network_card": (245.0, 0.0),
    "cable": (155.0, -115.0), "other": (140.0, 125.0),
}
SUPPORTED_CATEGORIES = tuple(BIN_COORDINATES)


def now():
    return datetime.now(timezone.utc).isoformat()


def inverse_kinematics(x, y):
    """Return shoulder/elbow radians for a two-link planar arm."""
    c = (x*x + y*y - LINK_1_MM**2 - LINK_2_MM**2) / (2*LINK_1_MM*LINK_2_MM)
    if c < -1 or c > 1:
        raise ValueError(f"Target ({x:.1f}, {y:.1f}) mm is outside the arm workspace.")
    c = max(-1.0, min(1.0, c))
    elbow = math.acos(c)
    shoulder = math.atan2(y, x) - math.atan2(
        LINK_2_MM*math.sin(elbow), LINK_1_MM + LINK_2_MM*math.cos(elbow)
    )
    return shoulder, elbow


def interpolate(start, end, steps=12):
    if not 2 <= steps <= 200:
        raise ValueError("steps must be between 2 and 200")
    return [
        {"shoulder_deg": math.degrees(start[0] + i/steps*(end[0]-start[0])),
         "elbow_deg": math.degrees(start[1] + i/steps*(end[1]-start[1]))}
        for i in range(steps+1)
    ]


class Inventory:
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS assets(
              id INTEGER PRIMARY KEY AUTOINCREMENT, label TEXT NOT NULL,
              category TEXT NOT NULL, serial_number TEXT,
              condition TEXT NOT NULL DEFAULT 'uninspected',
              status TEXT NOT NULL DEFAULT 'queued', created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS tasks(
              id INTEGER PRIMARY KEY AUTOINCREMENT, asset_id INTEGER NOT NULL,
              action TEXT NOT NULL, status TEXT NOT NULL, details TEXT NOT NULL,
              created_at TEXT NOT NULL,
              FOREIGN KEY(asset_id) REFERENCES assets(id));
            """)

    def connect(self):
        c = sqlite3.connect(self.db_path)
        c.row_factory = sqlite3.Row
        return c

    def add_asset(self, label, category, serial_number="", condition="uninspected"):
        category = category.strip().lower()
        if category not in SUPPORTED_CATEGORIES:
            raise ValueError("Unsupported component category.")
        if not label.strip():
            raise ValueError("Asset label is required.")
        with self.connect() as c:
            cur = c.execute(
                "INSERT INTO assets(label,category,serial_number,condition,status,created_at) VALUES(?,?,?,?,?,?)",
                (label.strip(), category, serial_number.strip(), condition, "queued", now()))
            return dict(c.execute("SELECT * FROM assets WHERE id=?", (cur.lastrowid,)).fetchone())

    def get_asset(self, asset_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM assets WHERE id=?", (asset_id,)).fetchone()
            return dict(r) if r else None

    def list_assets(self):
        with self.connect() as c:
            return [dict(r) for r in c.execute("SELECT * FROM assets ORDER BY id DESC")]

    def set_status(self, asset_id, status):
        with self.connect() as c:
            c.execute("UPDATE assets SET status=? WHERE id=?", (status, asset_id))

    def add_task(self, asset_id, action, status, details):
        with self.connect() as c:
            c.execute("INSERT INTO tasks(asset_id,action,status,details,created_at) VALUES(?,?,?,?,?)",
                      (asset_id, action, status, details, now()))

    def list_tasks(self, limit=50):
        with self.connect() as c:
            return [dict(r) for r in c.execute(
                "SELECT * FROM tasks ORDER BY id DESC LIMIT ?", (limit,))]


class ArmSimulator:
    """Software simulator only; no physical motor commands are issued."""
    def __init__(self, inventory=None):
        self.inventory = inventory or Inventory()
        self.emergency_stopped = False
        self.last_plan = None

    def status(self):
        return {"mode": "simulation", "emergency_stopped": self.emergency_stopped,
                "hardware_connected": False,
                "last_asset_id": self.last_plan["asset_id"] if self.last_plan else None}

    def emergency_stop(self):
        self.emergency_stopped = True
        return self.status()

    def reset_stop(self):
        self.emergency_stopped = False
        return self.status()

    def plan(self, asset):
        pick = (185.0, 65.0)
        place = BIN_COORDINATES[asset["category"]]
        pick_j = inverse_kinematics(*pick)
        place_j = inverse_kinematics(*place)
        return {
            "asset_id": asset["id"], "category": asset["category"],
            "pick_xy_mm": pick, "place_xy_mm": place,
            "pick_joints_deg": tuple(map(math.degrees, pick_j)),
            "place_joints_deg": tuple(map(math.degrees, place_j)),
            "pick_trajectory": interpolate((0.0, 0.0), pick_j),
            "place_trajectory": interpolate(pick_j, place_j),
        }

    def execute(self, asset_id):
        if self.emergency_stopped:
            raise RuntimeError("Emergency stop is active. Reset before simulation.")
        asset = self.inventory.get_asset(asset_id)
        if not asset:
            raise ValueError("Asset not found.")
        if asset["status"] == "sorted":
            raise ValueError("Asset has already been sorted.")
        plan = self.plan(asset)
        self.last_plan = plan
        self.inventory.set_status(asset_id, "sorted")
        details = f"Simulated pick {plan['pick_xy_mm']} mm -> place {plan['place_xy_mm']} mm; no physical motors activated."
        self.inventory.add_task(asset_id, "pick_and_place", "completed_simulation", details)
        return {**plan, "status": "completed_simulation", "asset": asset,
                "hardware_connected": False,
                "message": "Simulation completed. No physical robot was moved."}
