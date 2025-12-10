import time
import requests
import sys
from datetime import datetime
from backend_team_simulator_4 import generate_token_for_backend_team # We won't use this anymore, we use the new system
# Import the new Auth System functions directly to simulate the backend calls
from auth_system_6 import login_user, refresh_access_token

API_URL = "http://127.0.0.1:8000/analyze-data"

def call_ai_api(access_token):
    """Helper to call your AI service"""
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = requests.post(API_URL, headers=headers)
        return response.status_code, response.json()
    except Exception as e:
        return 0, str(e)

print("--- COMPREHENSIVE CLIENT SIMULATION (Refresh Flow) ---")
print("1. [Client] Logging in...")
tokens = login_user("sadik")
access_token = tokens["access_token"]
refresh_token = tokens["refresh_token"]

print(f"\n[Client] Received Access Token (Starts with): {access_token}...")
print(f"[Client] Received Refresh Token (Starts with): {refresh_token}...")

# ---------------------------------------------------------
# STEP 2: IMMEDIATE CALL (Should Work)
# ---------------------------------------------------------
print("\n2. [Client] Calling AI Service IMMEDIATELY...")
status_code, data = call_ai_api(access_token)
if status_code == 200:
    print("   [SUCCESS] API accepted the token.")
else:
    print(f"   [FAILED] {status_code} - {data}")

# ---------------------------------------------------------
# STEP 3: WAIT FOR EXPERIATION (30s Token -> Wait 35s)
# ---------------------------------------------------------
print("\n3. [Client] Waiting 35 seconds for token to expire...")
for i in range(35, 0, -1):
    sys.stdout.write(f"\r   Waiting... {i}s ")
    sys.stdout.flush()
    time.sleep(1)
print("\n   Done waiting.")

# ---------------------------------------------------------
# STEP 4: CALL WITH EXPIRED TOKEN (Should Fail)
# ---------------------------------------------------------
print("\n4. [Client] Calling AI Service with EXPIRED token (Expecting 401)...")
status_code, data = call_ai_api(access_token)
if status_code == 401:
    print("   [EXPECTED] API rejected the token: ", data)
else:
    print(f"   [UNEXPECTED] Status: {status_code} - {data}")

# ---------------------------------------------------------
# STEP 5: REFRESH THE TOKEN
# ---------------------------------------------------------
print("\n5. [Client] Token expired! Using Refresh Token to get a new one...")
new_tokens = refresh_access_token(refresh_token)

if new_tokens:
    new_access_token = new_tokens["access_token"]
    print(f"   [Client] Got NEW Access Token: {new_access_token[:10]}...")
    
    # ---------------------------------------------------------
    # STEP 6: RETRY CALL (Should Work)
    # ---------------------------------------------------------
    print("\n6. [Client] Retrying AI Service with NEW token...")
    status_code, data = call_ai_api(new_access_token)
    if status_code == 200:
        print("   [SUCCESS] API accepted the NEW token!")
    else:
        print(f"   [FAILED] {status_code} - {data}")
else:
    print("   [FAILED] Refresh Token was rejected!")
