import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from jose import jwt, JWTError

# Load configuration
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

# -----------------------------------------------------------------------------
# BACKEND TEAM'S AUTHENTICATION LOGIC
# -----------------------------------------------------------------------------

def create_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def login_user(username: str):
    """
    Simulates a login.
    Returns:
        access_token: Valid for ONLY 30 SECONDS (for testing)
        refresh_token: Valid for 7 DAYS
    """
    print(f"[Auth System] Logging in user '{username}'...")
    
    # 1. Create Short-Lived Access Token (30s)
    access_token_expires = timedelta(seconds=30)
    access_token = create_token(
        data={"sub": username, "type": "access"},
        expires_delta=access_token_expires
    )
    
    # 2. Create Long-Lived Refresh Token (7 days)
    refresh_token_expires = timedelta(days=7)
    refresh_token = create_token(
        data={"sub": username, "type": "refresh"},
        expires_delta=refresh_token_expires
    )
    
    return {
        "access_token": access_token, 
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

def refresh_access_token(refresh_token: str):
    """
    Simulates the /refresh-token endpoint.
    Takes a Refresh Token -> Returns a NEW Access Token.
    """
    print(f"[Auth System] Validating Refresh Token...")
    
    try:
        # Decode and Verify the Refresh Token
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Check if it is actually a refresh token
        if payload.get("type") != "refresh":
            raise Exception("Invalid token type. Expected 'refresh'.")
        
        username = payload.get("sub")
        
        # In a real app, we would check if the user is still active in DB here.
        
        # Issue a NEW Access Token (30s)
        new_access_token = create_token(
            data={"sub": username, "type": "access"},
            expires_delta=timedelta(seconds=30)
        )
        
        print(f"[Auth System] Check passed. Issuing new Access Token for '{username}'.")
        return {"access_token": new_access_token, "token_type": "bearer"}
        
    except JWTError as e:
        print(f"[Auth System] Refresh Failed: {e}")
        return None
    except Exception as e:
        print(f"[Auth System] Error: {e}")
        return None
