import os
from datetime import datetime, timedelta, timezone
from typing import Union
from dotenv import load_dotenv
from passlib.context import CryptContext
from jose import jwt

# 1. Load Environment Variables
# We keep secrets in a .env file so they aren't hardcoded in our code.
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = 30

print("--- CONFIGURATION ---")
print(f"Algorithm: {ALGORITHM}")
print(f"Secret Key (first 5 chars): {SECRET_KEY[:5]}...")
print("-" * 20)

# 2. PASSWORD HASHING SETUP
# We use 'bcrypt' to hash passwords. It's slow on purpose, making it hard to crack.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Hash a plain password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if a plain password matches the hash."""
    return pwd_context.verify(plain_password, hashed_password)

# Learning Step: Let's test hashing
print("\n--- 1. PASSWORD HASHING DEMO ---")
my_password = "supersecretpassword"
hashed_pw = get_password_hash(my_password)
print(f"Plain Password: {my_password}")
print(f"Hashed Password: {hashed_pw}")

# Verify
is_match = verify_password("supersecretpassword", hashed_pw)
print(f"Does 'supersecretpassword' match? {is_match}")
is_match_wrong = verify_password("wrongpassword", hashed_pw)
print(f"Does 'wrongpassword' match? {is_match_wrong}")


# 3. JWT TOKEN BASICS
# A JWT is just a JSON dictionary encoded into a string that is signed by us.
print("\n--- 2. JWT TOKEN DEMO ---")

def create_access_token(data: dict):
    """Create a JWT token with an expiration time."""
    to_encode = data.copy()
    
    # Set expiration
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # Encode (create the token)
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):
    """Decode and verify the token."""
    try:
        decoded_data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return decoded_data
    except Exception as e:
        print(f"Error decoding token: {e}")
        return None

# Learning Step: Create a token for a user
user_data = {"sub": "sadik@example.com", "role": "admin"}
token = create_access_token(user_data)
print(f"Data to encode: {user_data}")
print(f"Generated Token: {token}")

# Learning Step: Read the token back
decoded = decode_access_token(token)
print(f"Decoded Data: {decoded}")
