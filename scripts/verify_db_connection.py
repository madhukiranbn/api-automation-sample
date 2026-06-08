"""
Quick DB connection verification script.
Run: python scripts/verify_db_connection.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db_client import DBClient

def main():
    print("=" * 60)
    print("DB Connection Verification")
    print("=" * 60)

    try:
        with DBClient() as db:
            model_id = db.fetch_scalar(
                "SELECT TOP 1 CAST(Id AS NVARCHAR(36)) FROM settings.DeviceModel"
            )
            controller_id = db.fetch_scalar(
                "SELECT TOP 1 CAST(Id AS NVARCHAR(36)) FROM settings.DeviceController"
            )

        print(f"[PASS] DB connection successful")
        print(f"[PASS] modelId      : {model_id}")
        print(f"[PASS] controllerId : {controller_id}")

    except Exception as exc:
        print(f"[FAIL] DB connection failed: {exc}")
        sys.exit(1)

    print("=" * 60)


if __name__ == "__main__":
    main()
