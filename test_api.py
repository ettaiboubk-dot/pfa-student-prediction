import requests
import json
import pandas as pd
import io

BASE_URL = "http://127.0.0.1:8001"

print("=" * 80)
print("TESTING PFA STUDENT PREDICTION BACKEND API")
print("=" * 80)

# Test 1: Check if API is alive
print("\n1. Testing API health...")
try:
    resp = requests.get(f"{BASE_URL}/")
    print(f"   Status: {resp.status_code}")
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 2: Get all students
print("\n2. Getting all students...")
try:
    resp = requests.get(f"{BASE_URL}/students")
    if resp.status_code == 200:
        students = resp.json()
        print(f"   Found {len(students)} students")
        if students:
            print(f"   First student: {students[0]}")
    else:
        print(f"   Status: {resp.status_code}")
        print(f"   Error: {resp.text}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 3: Get first student details with grades
print("\n3. Getting student details with grades...")
try:
    resp = requests.get(f"{BASE_URL}/students")
    if resp.status_code == 200 and resp.json():
        student_id = resp.json()[0].get('id')
        if student_id:
            resp = requests.get(f"{BASE_URL}/students/{student_id}")
            print(f"   Status: {resp.status_code}")
            student_data = resp.json()
            print(f"   Student: {student_data.get('prenom')} {student_data.get('nom')}")
            print(f"   Has Moyenne_S1: {'Moyenne_S1' in student_data}")
            print(f"   Has Moyenne_S2: {'Moyenne_S2' in student_data}")
            if 'Moyenne_S1' in student_data:
                print(f"   Moyenne_S1: {student_data['Moyenne_S1']}")
                print(f"   Moyenne_S2: {student_data['Moyenne_S2']}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 4: Make a prediction
print("\n4. Testing prediction endpoint...")
try:
    prediction_data = {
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
    resp = requests.post(f"{BASE_URL}/predict", json=prediction_data)
    print(f"   Status: {resp.status_code}")
    print(f"   Response: {resp.json()}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 5: Batch prediction with CSV
print("\n5. Testing batch prediction with CSV...")
try:
    # Create a test CSV
    csv_data = """Mathematiques_S1,Anglais_S1,Francais_S1,Structures_Donnees,Systemes_Exploitation,Bases_Donnees,Reseaux,PFA,Absences
14.5,13.0,12.0,15.0,14.0,13.5,12.5,16.0,2
13.0,12.5,11.5,14.0,13.5,12.0,11.5,15.0,3
15.0,14.0,13.5,16.0,15.5,14.5,13.0,17.0,1"""
    
    files = {'file': ('test.csv', io.BytesIO(csv_data.encode()), 'text/csv')}
    resp = requests.post(f"{BASE_URL}/batch-predict", files=files)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        result = resp.json()
        print(f"   Predictions returned: {len(result.get('predictions', []))} rows")
        if result.get('predictions'):
            print(f"   First prediction: {result['predictions'][0]}")
    else:
        print(f"   Error: {resp.text}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 6: Dashboard stats
print("\n6. Testing dashboard stats...")
try:
    resp = requests.get(f"{BASE_URL}/dashboard/stats")
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        stats = resp.json()
        print(f"   Dashboard data: {json.dumps(stats, indent=2)[:500]}...")
    else:
        print(f"   Error: {resp.text[:200]}")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n" + "=" * 80)
print("TESTING COMPLETE")
print("=" * 80)
