
import sqlite3
from pathlib import Path
from datetime import datetime


# Database location
DB_PATH = Path(__file__).resolve().parent / "ids_logs.db"


def create_database():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Table for network connections
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS connections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            process TEXT,
            pid INTEGER,
            local_ip TEXT,
            local_port INTEGER,
            remote_ip TEXT,
            remote_port INTEGER,
            status TEXT
        )
    """)

    # Table for security alerts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            alert_type TEXT,
            remote_ip TEXT,
            ports_contacted INTEGER,
            severity TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_connections(connections):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    timestamp = datetime.now().isoformat(timespec="seconds")

    for item in connections:

        cursor.execute("""
            INSERT INTO connections
            (timestamp, process, pid, local_ip, local_port,
             remote_ip, remote_port, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            item["Process"],
            item["PID"],
            item["Local IP"],
            item["Local Port"],
            item["Remote IP"],
            item["Remote Port"],
            item["Status"]
        ))

    connection.commit()
    connection.close()


def save_alerts(alerts):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    timestamp = datetime.now().isoformat(timespec="seconds")

    for alert in alerts:

        cursor.execute("""
            INSERT INTO alerts
            (timestamp, alert_type, remote_ip, ports_contacted, severity)
            VALUES (?, ?, ?, ?, ?)
        """, (
            timestamp,
            alert["Alert"],
            alert["Remote IP"],
            alert["Ports Contacted"],
            alert["Severity"]
        ))

    connection.commit()
    connection.close()


def get_recent_alerts(limit=20):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM alerts
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    results = cursor.fetchall()
    connection.close()

    return results


if __name__ == "__main__":

    create_database()

    print("Database created successfully!")
