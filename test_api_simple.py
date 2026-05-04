import requests
import json
import time

BASE_URL = "http://127.0.0.1:8001"

# Give the server a moment to stabilize
time.sleep(1)

print("\n=== TESTING BACKEND API ===\n")

# Test 1: Health check
print("1. API Health Check:")
try:
    resp = requests.get(f"{BASE_URL}/", timeout=5)
    print(f"   ✓ Status: {resp.status_code}")
    print(f"   ✓ Message: {resp.json()}")
except Exception as e:
    print(f"   ✗ Error: {str(e)[:100]}")

# Test 2: Get students
print("\n2. Get Students:")
try:
    resp = requests.get(f"{BASE_URL}/students", timeout=5)
    if resp.status_code == 200:
        students = resp.json()
        print(f"   ✓ Total students: {len(students)}")
        if students:
            s = students[0]
            print(f"   ✓ Sample: ID={s.get('id')}, Name={s.get('prenom')} {s.get('nom')}")
    else:
        print(f"   ✗ Status: {resp.status_code}")
except Exception as e:
    print(f"   ✗ Error: {str(e)[:100]}")

# Test 3: Prediction
print("\n3. Individual Prediction:")
try:
    data = {
        "Mathematiques_S1": 14.5,
        "Anglais_S1": 13.0,
        "Francais_S1": 12.0,
        "Structures_Donnees": 15.0,
        "Systemes_Exploitation": 14.0,
        "Bases_Donnees": 13.5,
        "Reseaux": 12.5,
        "PFA": 16.0,
        "Absences": 2
    }
    resp = requests.post(f"{BASE_URL}/predict", json=data, timeout=10)
    result = resp.json()
    if resp.status_code == 200:
        print(f"   ✓ Prediction: {result}")
    else:
        print(f"   ✗ Error: {result}")
except Exception as e:
    print(f"   ✗ Error: {str(e)[:100]}")

print("\n=== TESTING COMPLETE ===\n")
