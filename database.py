
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "netops360.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                ip_address TEXT UNIQUE NOT NULL,
                device_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS monitoring_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                response_time REAL,
                checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (device_id) REFERENCES devices(id)
            )
        """)

        # Database migration
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(monitoring_logs)"
            ).fetchall()
        }

        new_columns = {
            "packet_loss": "INTEGER",
            "packets_sent": "INTEGER",
            "packets_received": "INTEGER"
        }

        for column, data_type in new_columns.items():
            if column not in existing_columns:
                connection.execute(
                    f"ALTER TABLE monitoring_logs "
                    f"ADD COLUMN {column} {data_type}"
                )

        connection.commit()

    finally:
        connection.close()


def add_device(name, ip_address, device_type):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO devices (name, ip_address, device_type)
            VALUES (?, ?, ?)
            """,
            (name, ip_address, device_type)
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_all_devices():
    connection = get_connection()

    try:
        return connection.execute(
            "SELECT * FROM devices ORDER BY id DESC"
        ).fetchall()

    finally:
        connection.close()


def get_device_by_id(device_id):
    connection = get_connection()

    try:
        return connection.execute(
            "SELECT * FROM devices WHERE id = ?",
            (device_id,)
        ).fetchone()

    finally:
        connection.close()


def update_device(device_id, name, ip_address, device_type):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE devices
            SET name = ?, ip_address = ?, device_type = ?
            WHERE id = ?
            """,
            (name, ip_address, device_type, device_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_device(device_id):
    connection = get_connection()

    try:
        # Delete related monitoring history first
        connection.execute(
            "DELETE FROM monitoring_logs WHERE device_id = ?",
            (device_id,)
        )

        cursor = connection.execute(
            "DELETE FROM devices WHERE id = ?",
            (device_id,)
        )

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def save_monitoring_result(
    device_id,
    status,
    response_time,
    packet_loss=100,
    packets_sent=4,
    packets_received=0
):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO monitoring_logs (
                device_id,
                status,
                response_time,
                packet_loss,
                packets_sent,
                packets_received
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                device_id,
                status,
                response_time,
                packet_loss,
                packets_sent,
                packets_received
            )
        )

        connection.commit()

    finally:
        connection.close()


def get_latest_logs():
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT monitoring_logs.*, devices.name,
                   devices.ip_address
            FROM monitoring_logs
            JOIN devices
                ON devices.id = monitoring_logs.device_id
            ORDER BY monitoring_logs.id DESC
            LIMIT 50
            """
        ).fetchall()

    finally:
        connection.close()


def get_device_logs(device_id):
    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT *
            FROM monitoring_logs
            WHERE device_id = ?
            ORDER BY id DESC
            LIMIT 100
            """,
            (device_id,)
        ).fetchall()

    finally:
        connection.close()
