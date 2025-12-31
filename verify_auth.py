import requests

BASE_URL = "http://127.0.0.1:8000"

def test_auth_flow():
    # 1. Register
    print("1. Registering user...")
    reg_data = {"email": "test@example.com", "password": "password123"}
    resp = requests.post(f"{BASE_URL}/auth/register", json=reg_data)
    if resp.status_code != 200:
        print(f"Registration failed: {resp.text}")
        return
    token = resp.json()["access_token"]
    print("User registered successfully.")

    # 2. Login
    print("\n2. Logging in...")
    login_data = {"username": "test@example.com", "password": "password123"}
    resp = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        return
    token = resp.json()["access_token"]
    print("Login successful.")

    # 3. Protected Search
    print("\n3. Testing Protected Search...")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/search?query=test", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"Search successful! Credits: {data.get('credits_remaining')}")
        if data.get('credits_remaining') == 2:
             print("SUCCESS: Credits deducted correctly.")
        else:
             print(f"WARNING: Unexpected credits: {data.get('credits_remaining')}")
    else:
        print(f"Search failed: {resp.text}")

    # 4. Public Dashboard
    print("\n4. Testing Public Dashboard...")
    resp = requests.get(f"{BASE_URL}/")
    if resp.status_code == 200:
         print("Dashboard loaded.")
    else:
         print(f"Dashboard failed: {resp.status_code}")

if __name__ == "__main__":
    test_auth_flow()
