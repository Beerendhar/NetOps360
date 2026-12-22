
import unittest
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch

import database


class TestDatabase(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.db_patcher = patch.object(
            database,
            "DB_PATH",
            self.db_path
        )

        self.db_patcher.start()

        database.initialize_database()

    def tearDown(self):

        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_add_device(self):

        device_id = database.add_device(
            "Test Router",
            "192.168.1.1",
            "Router"
        )

        devices = database.get_all_devices()

        self.assertGreater(device_id, 0)
        self.assertEqual(len(devices), 1)
        self.assertEqual(devices[0]["name"], "Test Router")

    def test_duplicate_ip_address(self):

        database.add_device(
            "Router 1",
            "192.168.1.1",
            "Router"
        )

        with self.assertRaises(sqlite3.IntegrityError):

            database.add_device(
                "Router 2",
                "192.168.1.1",
                "Router"
            )

    def test_update_device(self):

        device_id = database.add_device(
            "Old Router",
            "192.168.1.1",
            "Router"
        )

        database.update_device(
            device_id,
            "New Router",
            "192.168.1.2",
            "Router"
        )

        updated_device = database.get_device_by_id(device_id)

        self.assertEqual(
            updated_device["name"],
            "New Router"
        )

        self.assertEqual(
            updated_device["ip_address"],
            "192.168.1.2"
        )

    def test_save_monitoring_result(self):

        device_id = database.add_device(
            "Test Server",
            "192.168.1.10",
            "Server"
        )

        database.save_monitoring_result(
            device_id,
            "Online",
            5.5,
            0,
            4,
            4
        )

        logs = database.get_latest_logs()

        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["status"], "Online")
        self.assertEqual(logs[0]["packet_loss"], 0)

    def test_delete_device(self):

        device_id = database.add_device(
            "Delete Router",
            "192.168.1.5",
            "Router"
        )

        database.save_monitoring_result(
            device_id,
            "Online",
            2.0,
            0,
            4,
            4
        )

        database.delete_device(device_id)

        deleted_device = database.get_device_by_id(device_id)

        self.assertIsNone(deleted_device)
        self.assertEqual(len(database.get_latest_logs()), 0)


if __name__ == "__main__":
    unittest.main()
