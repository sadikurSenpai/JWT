import requests
import os
from datetime import datetime
from dotenv import load_dotenv

# 1. SETUP
# We need to generate a valid token first (simulating the login we did before)
# For this script, I'll import the generator function we made in file 4.
from backend_team_simulator_4 import generate_token_for_backend_team

# Load env to make sure everything works
load_dotenv()

print("--- CLIENT SIMULATION (Frontend/Backend Team) ---")

# Step 1: Get the Token (In real life, this comes from a login response)
print("\n[Client] Logging in to get token...")
token = generate_token_for_backend_team("sadik", "super-admin")
print(f"[Client] Got token: {token[:20]}...")


# -----------------------------------------------------------------------------
# THE IMPORTANT PART: HOW TO SEND THE TOKEN
# -----------------------------------------------------------------------------
# Whether it's React, Vue, Mobile App, or another Python backend,
# the rule is the same:
# Put the token in the 'Authorization' HEADER.
# Format: "Bearer <token>"

api_url = "http://127.0.0.1:8000/analyze-data"

headers = {
    "Authorization": f"Bearer {token}"
}

print(f"\n[Client] Sending POST request to {api_url}...")
print(f"[Client] Header: {headers}")

try:
    response = requests.post(api_url, headers=headers)
    
    print(f"\n[Client] Status Code: {response.status_code}")
    print("[Client] Response Body:")
    print(response.json())
    
except Exception as e:
    print(f"Error calling API. Is the server running? {e}")


# -----------------------------------------------------------------------------
# WHAT HAPPENS IF WE FORGET THE HEADER?
# -----------------------------------------------------------------------------
print("\n[Client] Now trying WITHOUT the token...")
bad_response = requests.post(api_url) # No headers!
print(f"[Client] Status Code: {bad_response.status_code}")
print(bad_response.json())
