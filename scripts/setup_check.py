#!/usr/bin/env python3

"""
Framework setup verification script.
"""

from config.settings import config
from services.api_client import APIClient
from utils.logger import get_logger
from utils.validators import ResponseValidator

logger = get_logger(__name__)


def main():
    """Run framework setup validation."""

    try:
        print("=" * 60)
        print("PickPro 2.0 API Automation - Setup Verification")
        print("=" * 60)

        print("\n[INFO] Validating framework imports...")
        print("[PASS] All imports successful")

        print("\n[INFO] Loading configuration...")
        print(f"[PASS] Environment: {config.environment}")

        print("\n[INFO] Creating API client...")
        client = APIClient()
        print("[PASS] API client created successfully")

        print("\n[INFO] Validating API connectivity...")

        response = client.get("/health")

        ResponseValidator.validate_status_code(
            response,
            [200, 404],
        )

        print(
            f"[PASS] API connectivity validated "
            f"(Status Code: {response.status_code})"
        )

        client.close()

        print("\n" + "=" * 60)
        print("[SUCCESS] Framework setup verification completed")
        print("=" * 60)

    except ImportError as exception:
        print(f"\n[ERROR] Import error: {exception}")

        print(
            "Install dependencies using:\n"
            "pip install -r requirements.txt"
        )

    except Exception as exception:
        print(f"\n[ERROR] Setup verification failed: {exception}")


if __name__ == "__main__":
    main()