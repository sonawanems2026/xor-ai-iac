import json
import os
import sys
from pathlib import Path

import requests
from azure.identity import DefaultAzureCredential


BASE_DIR = Path(__file__).resolve().parent
INDEX_DIR = BASE_DIR / "indexes"

SEARCH_ENDPOINT = os.environ["SEARCH_ENDPOINT"].rstrip("/")

API_VERSION = os.getenv(
    "SEARCH_API_VERSION",
    "2024-07-01"
)


def deploy_index(index_file, headers):

    index_definition = json.loads(
        index_file.read_text(encoding="utf-8")
    )

    index_name = index_definition["name"]

    print(f"\nDeploying index: {index_name}")

    url = (
        f"{SEARCH_ENDPOINT}/indexes('{index_name}')"
        f"?api-version={API_VERSION}"
    )

    response = requests.get(
        url,
        headers=headers,
        timeout=60
    )

    request_headers = headers.copy()

    if response.status_code == 200:

        print(f"Updating existing index: {index_name}")

        etag = response.json().get("@odata.etag")

        if etag:
            request_headers["If-Match"] = etag

    elif response.status_code == 404:

        print(f"Creating new index: {index_name}")

        request_headers["If-None-Match"] = "*"

    else:
        response.raise_for_status()

    result = requests.put(
        url,
        headers=request_headers,
        json=index_definition,
        timeout=120
    )

    if not result.ok:
        print(result.text)

    result.raise_for_status()

    print(f"SUCCESS: {index_name}")


def main():

    index_files = sorted(INDEX_DIR.glob("*.json"))

    if not index_files:
        raise RuntimeError(
            "No index JSON files found."
        )

    credential = DefaultAzureCredential()

    token = credential.get_token(
        "https://search.azure.com/.default"
    ).token

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

    failed = []

    for index_file in index_files:

        try:
            deploy_index(index_file, headers)

        except Exception as error:
            print(f"FAILED: {index_file.name}: {error}")
            failed.append(index_file.name)

    if failed:
        print(f"Failed indexes: {failed}")
        sys.exit(1)

    print("\nAll Azure AI Search indexes deployed successfully.")


if __name__ == "__main__":
    main()