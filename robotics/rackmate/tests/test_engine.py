import math
import tempfile
import unittest
from pathlib import Path

from engine import ArmSimulator, Inventory, inverse_kinematics


class RackMateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.inventory = Inventory(str(Path(self.temp.name) / "test.db"))
        self.arm = ArmSimulator(self.inventory)

    def tearDown(self):
        self.temp.cleanup()

    def test_inverse_kinematics_reaches_target(self):
        x, y = 185.0, 65.0
        shoulder, elbow = inverse_kinematics(x, y)
        reached_x = 160*math.cos(shoulder) + 140*math.cos(shoulder+elbow)
        reached_y = 160*math.sin(shoulder) + 140*math.sin(shoulder+elbow)
        self.assertAlmostEqual(reached_x, x, places=5)
        self.assertAlmostEqual(reached_y, y, places=5)

    def test_rejects_unreachable_target(self):
        with self.assertRaises(ValueError):
            inverse_kinematics(500, 500)

    def test_pick_place_updates_inventory(self):
        asset = self.inventory.add_asset("Test SSD", "ssd")
        result = self.arm.execute(asset["id"])
        self.assertEqual(result["status"], "completed_simulation")
        self.assertEqual(self.inventory.get_asset(asset["id"])["status"], "sorted")
        self.assertFalse(result["hardware_connected"])

    def test_emergency_stop_blocks_motion(self):
        asset = self.inventory.add_asset("Test RAM", "ram")
        self.arm.emergency_stop()
        with self.assertRaises(RuntimeError):
            self.arm.execute(asset["id"])

    def test_unknown_category_rejected(self):
        with self.assertRaises(ValueError):
            self.inventory.add_asset("Mystery part", "unknown")


if __name__ == "__main__":
    unittest.main()
