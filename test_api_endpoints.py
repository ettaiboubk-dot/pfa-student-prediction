#!/usr/bin/env python
"""Test API endpoints"""

import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("TEST /dashboard/stats")
print("=" * 60)

try:
    response = requests.get(f"{BASE_URL}/dashboard/stats", timeout=5)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(response.text)
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("TEST /dashboard/analysis")
print("=" * 60)

try:
    response = requests.get(f"{BASE_URL}/dashboard/analysis", timeout=5)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(response.text)
except Exception as e:
    print(f"Error: {e}")
