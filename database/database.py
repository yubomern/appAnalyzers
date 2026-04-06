#!/usr/bin/env python3
"""
Manage SQLite database for crash dumps.
Schema is loaded from database/schema.sql instead of hardcoded strings.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional


SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")


class CrashDatabase:
    def __init__(self, db_path: str = "crash_dumps.db"):
        self.db_path = db_path
        self.init_database()

    # ------------------------------------------------------------------ #
    #  Internal helpers
    # ------------------------------------------------------------------ #

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Execute schema.sql to create tables / indexes (idempotent)."""
        if not os.path.exists(SCHEMA_PATH):
            raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

        with open(SCHEMA_PATH, "r") as f:
            schema_sql = f.read()

        conn = self._connect()
        try:
            # executescript handles multiple statements separated by ';'
            conn.executescript(schema_sql)
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------ #
    #  Write
    # ------------------------------------------------------------------ #

    def add_crash(self, crash_data: Dict) -> int:
        """Insert a crash record and its call-stack frames. Returns new id."""
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO crashes (
                    timestamp, unix_timestamp, type, file, line, function,
                    process_id, thread_id, stack_depth, cpu_usage,
                    memory_used_kb, memory_total_kb, probable_cause,
                    severity, confidence_score, raw_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    crash_data.get("timestamp", ""),
                    crash_data.get("unix_timestamp", 0),
                    crash_data.get("type", 0),
                    crash_data.get("file", ""),
                    crash_data.get("line", 0),
                    crash_data.get("function", ""),
                    crash_data.get("process_id", 0),
                    crash_data.get("thread_id", 0),
                    crash_data.get("stack_depth", 0),
                    crash_data.get("system_metrics", {}).get("cpu_usage_percent", 0),
                    crash_data.get("system_metrics", {}).get("memory_used_kb", 0),
                    crash_data.get("system_metrics", {}).get("memory_total_kb", 0),
                    crash_data.get("analysis", {}).get("probable_cause", ""),
                    crash_data.get("analysis", {}).get("severity", ""),
                    crash_data.get("analysis", {}).get("confidence_score", 0),
                    json.dumps(crash_data),
                ),
            )
            crash_id = cursor.lastrowid

            for idx, addr in enumerate(crash_data.get("call_stack", [])):
                cursor.execute(
                    """
                    INSERT INTO call_stack (crash_id, frame_index, address)
                    VALUES (?, ?, ?)
                    """,
                    (crash_id, idx, addr),
                )

            conn.commit()
            return crash_id
        finally:
            conn.close()

    # ------------------------------------------------------------------ #
    #  Read
    # ------------------------------------------------------------------ #

    def get_all_crashes(self, limit: int = 200) -> List[Dict]:
        """Return crashes ordered newest-first."""
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM crashes ORDER BY unix_timestamp DESC LIMIT ?",
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_crash_by_id(self, crash_id: int) -> Optional[Dict]:
        """Return a single crash record or None."""
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM crashes WHERE id = ?", (crash_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def get_call_stack(self, crash_id: int) -> List[Dict]:
        """Return call-stack frames for a crash."""
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM call_stack WHERE crash_id = ? ORDER BY frame_index",
                (crash_id,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_severity_counts(self) -> Dict[str, int]:
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT severity, COUNT(*) as cnt FROM crashes GROUP BY severity"
            )
            return {row["severity"]: row["cnt"] for row in cursor.fetchall()}
        finally:
            conn.close()

    def get_type_counts(self) -> Dict[int, int]:
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT type, COUNT(*) as cnt FROM crashes GROUP BY type"
            )
            return {row["type"]: row["cnt"] for row in cursor.fetchall()}
        finally:
            conn.close()

    def get_crashes_by_day(self) -> List[Dict]:
        """Return crash counts grouped by calendar day."""
        conn = self._connect()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT substr(timestamp, 1, 10) AS day, COUNT(*) AS cnt
                FROM crashes
                GROUP BY day
                ORDER BY day
                """
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_stats(self) -> Dict:
        """Return high-level stats dict."""
        crashes = self.get_all_crashes(limit=1000)
        severity_counts = self.get_severity_counts()
        latest = crashes[0]["timestamp"] if crashes else "N/A"
        return {
            "total": len(crashes),
            "severity_counts": severity_counts,
            "latest": latest,
        }
