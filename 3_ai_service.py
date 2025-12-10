import os
from typing import Union
from datetime import datetime, timezone
from dotenv import load_dotenv

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel

# -----------------------------------------------------------------------------
# 1. SETUP & CONFIGURATION
# -----------------------------------------------------------------------------
load_dotenv()

# We need the SAME Secret Key and Algorithm that the Backend Team uses.
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

app = FastAPI()

# "HTTPBearer" is a standard way to say "I expect a header: Authorization: Bearer <token>"
# This will also give us a nice "Lock" icon in the Swagger UI where we can paste the token.
security = HTTPBearer()


# -----------------------------------------------------------------------------
# 2. THE TOKEN VERIFICATION LOGIC (Your Gatekeeper)
# -----------------------------------------------------------------------------

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    This function will be used as a dependency to protect your AI endpoints.
    It does NOT generate tokens. It only verifies them.
    """
    token = credentials.credentials  # Extract the token string
    
    try:
        # Decode the token using the Secret Key.
        # If the signature is wrong (fake token), or expired, this will raise an error.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # You can extract data from the token if your AI needs it (e.g., user_id)
        # payload is a dictionary, e.g., {"sub": "sadik", "role": "admin", ...}
        return payload
        
    except JWTError as e:
        # If anything goes wrong with verification, reject the request.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid Token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


# -----------------------------------------------------------------------------
# 3. YOUR AI SERVICE ENDPOINTS
# -----------------------------------------------------------------------------

# This is a model for the response, just for clarity
class AIResponse(BaseModel):
    message: str
    user_info: dict
    timestamp: datetime


@app.post("/analyze-data", response_model=AIResponse)
async def run_ai_model(
    payload: dict = Depends(verify_token) # <--- THIS IS THE PROTECTION
):
    """
    This is your protected AI Endpoint.
    Only requests with a VALID token from the Backend Team can access this.
    """
    
    # If the code reaches here, the token matches the SECRET_KEY and is valid.
    # 'payload' contains the data that was inside the token.
    
    user_identifier = payload.get("sub")
    
    return {
        "message": f"AI Analysis complete for user: {user_identifier}",
        "user_info": payload,
        "timestamp": datetime.now(timezone.utc)
    }

@app.get("/")
def health_check():
    """Unprotected endpoint just to see if server is running."""
    return {"status": "AI Service is running"}
