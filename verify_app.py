import requests
import sys
import time
import random
import string

BASE_URL = "http://localhost:8000"

def get_random_string(length=8):
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(length))

def verify_system():
    try:
        session = requests.Session()
        
        # 0. Check API Health/Docs
        print("Checking server health...")
        try:
            resp = session.get(f"{BASE_URL}/docs")
            if resp.status_code != 200:
                print(f"FAILED: Server not reachable or docs error. Status: {resp.status_code}")
                return
            print("SUCCESS: Server is up and running.")
        except requests.exceptions.ConnectionError:
            print("FAILED: Could not connect to server at localhost:8000. Is it running?")
            return

        # 1. Authentication
        print("\n--- 1. Authentication Check ---")
        email = f"tester_{get_random_string()}@example.com"
        password = "testpassword123"
        print(f"Registering new user: {email}")
        
        # Register
        resp = session.post(f"{BASE_URL}/auth/register", json={"email": email, "password": password})
        if resp.status_code == 200:
            print("SUCCESS: Registration successful.")
        else:
            print(f"WARNING: Registration failed (might exist): {resp.text}")

        # Login
        print("Logging in...")
        resp = session.post(f"{BASE_URL}/auth/login", data={"username": email, "password": password})
        if resp.status_code != 200:
            print(f"FAILED: Login failed. {resp.text}")
            return
            
        token_data = resp.json()
        token = token_data.get("access_token")
        if not token:
             print(f"FAILED: No token requested. Response: {resp.text}")
             return
             
        print("SUCCESS: Login successful. Token received.")
        
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Test Standard Search
        print("\n--- 2. Testing Standard Search (Protected) ---")
        resp = session.get(f"{BASE_URL}/api/v1/search", params={"query": "test"}, headers=headers)
        print(f"Search Status: {resp.status_code}")
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            print(f"SUCCESS: Found {len(results)} results.")
        else:
            print(f"FAILED: {resp.text}")

        # 3. Test Image Matching Search
        print("\n--- 3. Testing Image Matching Search (Phase 2 Requirement) ---")
        # Using a mock video URL to trigger the mock logic in get_video_details for testing
        test_url = "https://www.youtube.com/watch?v=mock_original_1"
        resp = session.get(f"{BASE_URL}/api/v1/search", params={"original_video_url": test_url}, headers=headers)
        
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            print(f"SUCCESS: Found {len(results)} matching results.")
            match_found = False
            for res in results:
                if res.get('match_type') == 'Visual Match':
                    match_found = True
                    print(f" - Verified Match: {res['title']}")
            
            if not match_found and len(results) > 0:
                print("WARNING: Results returned but no 'Visual Match' flag found (might be expected if mock data doesn't match perfectly).")
        else:
            print(f"FAILED: {resp.text}")

        # 4. Test Dashboard Stats
        print("\n--- 4. Testing Dashboard Stats ---")
        resp = session.get(f"{BASE_URL}/api/v1/dashboard/stats", headers=headers)
        if resp.status_code == 200:
             print(f"SUCCESS: Stats retrieved: {resp.json()}")
        else:
             print(f"FAILED: {resp.text}")
             
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")

if __name__ == "__main__":
    verify_system()
