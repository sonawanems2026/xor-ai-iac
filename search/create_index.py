import json
import os
import sys
from pathlib import Path

import requests


BASE_DIR = Path(__file__).resolve().parent
INDEX_DIR = BASE_DIR / "indexes"

SEARCH_ENDPOINT = os.environ["SEARCH_ENDPOINT"].rstrip("/")
SEARCH_ADMIN_KEY = os.environ["SEARCH_ADMIN_KEY"]

API_VERSION = os.getenv(
    "SEARCH_API_VERSION",
    "2024-07-01"
)


def deploy_index(index_file):

    with open(index_file, "r", encoding="utf-8") as file:
        index_definition = json.load(file)

    index_name = index_definition["name"]

    print(f"\nDeploying index: {index_name}")

    url = (
        f"{SEARCH_ENDPOINT}/indexes('{index_name}')"
        f"?api-version={API_VERSION}"
    )

    headers = {
        "api-key": SEARCH_ADMIN_KEY,
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

    # Check existing index
    response = requests.get(
        url,
        headers=headers,
        timeout=60
    )

    if response.status_code == 200:

        print(f"Index exists: {index_name}")
        print("Updating existing index...")

        etag = response.json().get("@odata.etag")

        if etag:
            headers["If-Match"] = etag

    elif response.status_code == 404:

        print(f"Index does not exist: {index_name}")
        print("Creating new index...")

        headers["If-None-Match"] = "*"

    else:
        response.raise_for_status()

    # Create or update index
    result = requests.put(
        url,
        headers=headers,
        json=index_definition,
        timeout=120
    )

    if not result.ok:
        print(f"Deployment failed: {index_name}")
        print(result.text)

    result.raise_for_status()

    print(f"SUCCESS: {index_name}")


def main():

    index_files = sorted(
        INDEX_DIR.glob("*.json")
    )

    if not index_files:
        raise RuntimeError(
            f"No index JSON files found in {INDEX_DIR}"
        )

    print(
        f"Found {len(index_files)} index definitions."
    )

    successful = []
    failed = []

    for index_file in index_files:

        try:

            deploy_index(index_file)

            successful.append(index_file.name)

        except Exception as error:

            print(
                f"FAILED: {index_file.name}: {error}"
            )

            failed.append(index_file.name)

    print("\n========== DEPLOYMENT SUMMARY ==========")

    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")

    if failed:

        for name in failed:
            print(f"FAILED: {name}")

        sys.exit(1)

    print("All indexes deployed successfully.")


if __name__ == "__main__":
    main()