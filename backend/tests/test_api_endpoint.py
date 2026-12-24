import os
import sys
import json
from fastapi.testclient import TestClient

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app

client = TestClient(app)

def test_endpoints():
    tests_dir = os.path.dirname(__file__)
    leaf_path = os.path.join(tests_dir, "sample_leaf.jpg")
    non_leaf_path = os.path.join(tests_dir, "sample_non_leaf.jpg")

    print("\n==================================================================")
    print("TEST 1: Calling /api/v1/diagnosis with REAL leaf image (Potato Early Blight)")
    print("==================================================================")
    with open(leaf_path, "rb") as f:
        response = client.post(
            "/api/v1/diagnosis",
            files={"file": ("sample_leaf.jpg", f, "image/jpeg")},
        )
    print(f"Status Code: {response.status_code}")
    leaf_json = response.json()
    print("JSON Response:")
    print(json.dumps(leaf_json, indent=2))

    print("\n==================================================================")
    print("TEST 2: Calling /api/v1/diagnosis with LOW-CONFIDENCE non-leaf image")
    print("==================================================================")
    with open(non_leaf_path, "rb") as f:
        response2 = client.post(
            "/api/v1/diagnosis",
            files={"file": ("sample_non_leaf.jpg", f, "image/jpeg")},
        )
    print(f"Status Code: {response2.status_code}")
    non_leaf_json = response2.json()
    print("JSON Response:")
    print(json.dumps(non_leaf_json, indent=2))
    print(f"\nneeds_expert = {non_leaf_json.get('needs_expert')}")
    print(f"review_reason = {non_leaf_json.get('review_reason')}")

    print("\n==================================================================")
    print("TEST 3: Calling /api/v1/diagnosis with NON-IMAGE upload (text file)")
    print("==================================================================")
    response3 = client.post(
        "/api/v1/diagnosis",
        files={"file": ("notes.txt", b"This is not a leaf photo", "text/plain")},
    )
    print(f"Status Code: {response3.status_code} (Expected 400)")
    print(f"Detail: {response3.json().get('detail')}")

    print("\n==================================================================")
    print("TEST 4: Calling /api/v1/diagnosis with OVERSIZED file (>15MB)")
    print("==================================================================")
    huge_bytes = b"0" * (16 * 1024 * 1024)
    response4 = client.post(
        "/api/v1/diagnosis",
        files={"file": ("giant.jpg", huge_bytes, "image/jpeg")},
    )
    print(f"Status Code: {response4.status_code} (Expected 413)")
    print(f"Detail: {response4.json().get('detail')}")

if __name__ == "__main__":
    test_endpoints()
