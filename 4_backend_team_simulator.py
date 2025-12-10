import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from jose import jwt

# Load the shared secret
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

def generate_token_for_backend_team(username: str, role: str):
    """
    Simulates the Backend Team creating a token for a user.
    """
    now = datetime.now(timezone.utc)
    # The token claims
    claims = {
        "sub": username,
        "role": role,
        "exp": now + timedelta(minutes=60), # Valid for 1 hour
        "iat": now # Issued at
    }
    
    encoded_jwt = jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

if __name__ == "__main__":
    print("--- BACKEND TEAM SIMULATOR ---")
    user = input("Enter username (default: 'sadik'): ") or "sadik"
    role = input("Enter role (default: 'premium'): ") or "premium"
    
    token = generate_token_for_backend_team(user, role)
    
    print("\nHere is the valid token from the 'Backend Team':")
    print("-" * 60)
    print(token)
    print("-" * 60)
    print("\nINSTRUCTIONS:")
    print("1. Run your AI service: uvicorn 3_ai_service:app --reload")
    print("2. Go to http://127.0.0.1:8000/docs")
    print("3. Click 'Authorize' and paste the token above.")
    print("4. Try the /analyze-data endpoint.")
