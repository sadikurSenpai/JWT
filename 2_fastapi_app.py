import os
from datetime import datetime, timedelta, timezone
from typing import Union
from dotenv import load_dotenv

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

# -----------------------------------------------------------------------------
# CONFIGURATION
# -----------------------------------------------------------------------------
load_dotenv()

# Secret key to sign the JWTs. If you change this, all existing tokens become invalid.
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()

# -----------------------------------------------------------------------------
# SECURITY TOOLS
# -----------------------------------------------------------------------------

# 1. Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 2. OAuth2 Scheme
# This tells FastAPI that the client should send the token in the "Authorization" header
# formatted as "Bearer <token>". The "tokenUrl" is the endpoint where the user logs in.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# -----------------------------------------------------------------------------
# MOCK DATABASE
# -----------------------------------------------------------------------------
# In a real app, this would be your SQL or NoSQL database.

def get_password_hash(password):
    return pwd_context.hash(password)

# Let's create a fake user 'sadik' with password 'secret'
fake_users_db = {
    "sadik": {
        "username": "sadik",
        "full_name": "Sadik The Developer",
        "email": "sadik@example.com",
        "hashed_password": get_password_hash("secret"),
        "disabled": False,
    }
}

# -----------------------------------------------------------------------------
# MODELS (Pydantic)
# -----------------------------------------------------------------------------

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Union[str, None] = None

class User(BaseModel):
    username: str
    email: Union[str, None] = None
    full_name: Union[str, None] = None
    disabled: Union[bool, None] = None

class UserInDB(User):
    hashed_password: str


# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None

def authenticate_user(db, username, password):
    user = get_user(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    # "sub" (subject) is a standard JWT claim for who the token is about
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# -----------------------------------------------------------------------------
# CORE DEPENDENCY: Get Current User
# -----------------------------------------------------------------------------
# This function is the gatekeeper. It runs on every protected request.

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Decode the token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
        
    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


# -----------------------------------------------------------------------------
# ENDPOINTS
# -----------------------------------------------------------------------------

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    # OAuth2PasswordRequestForm is a special FastAPI class that expects
    # 'username' and 'password' form fields.
    print(f"Login attempt for: {form_data.username}")
    
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create the token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Return it to the user
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """
    This endpoint is SECURE. 
    It requires a valid token because 'current_user' depends on 'get_current_active_user',
    which depends on 'get_current_user', which attempts to decode the token.
    """
    return current_user

@app.get("/users/sensitive-data")
async def read_own_items(current_user: User = Depends(get_current_active_user)):
    """Another protected endpoint."""
    return [{"item_id": "Foo", "owner": current_user.username}]

@app.get("/")
def home():
    return {"message": "Welcome! Go to /docs to test the login."}
