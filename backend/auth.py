from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from passlib.context import CryptContext
from database import get_connection
from jose import jwt, JWTError
from datetime import datetime, timedelta

SECRET_KEY = "super-secret-key-change-later"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

router = APIRouter()
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict):
    data["exp"] = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["user_id"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

class SignupRequest(BaseModel):
    name: str
    email: str
    username: str
    password: str

@router.post("/signup")
def signup(data: SignupRequest):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT COUNT(*) FROM app_users WHERE email=:e OR username=:u",
        {"e": data.email, "u": data.username}
    )

    if cur.fetchone()[0] > 0:
        raise HTTPException(400, "User already exists")

    cur.execute(
        """
        INSERT INTO app_users (user_id, name, email, username, hashed_password)
        VALUES (user_seq.NEXTVAL, :n, :e, :u, :p)
        """,
        {
            "n": data.name,
            "e": data.email,
            "u": data.username,
            "p": hash_password(data.password)
        }
    )

    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Signup successful"}

class LoginRequest(BaseModel):
    login: str
    password: str

@router.post("/login")
def login(data: LoginRequest):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT user_id, name, email, username, hashed_password
        FROM app_users
        WHERE email=:l OR username=:l
        """,
        {"l": data.login}
    )

    user = cur.fetchone()
    if not user or not verify_password(data.password, user[4]):
        raise HTTPException(401, "Invalid credentials")

    token = create_access_token({"user_id": user[0]})

    return {
        "access_token": token,
        "user": {
            "user_id": user[0],
            "name": user[1],
            "email": user[2],
            "username": user[3]
        }
    }
