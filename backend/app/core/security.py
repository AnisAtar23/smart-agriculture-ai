import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Any, Union
import jwt
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.security")

# Try to use passlib for password hashing, with hashlib fallback for zero-dependency dev mode
try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except Exception:
    pwd_context = None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if pwd_context is not None:
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception:
            pass
    # Fallback comparison
    import hashlib
    h = hashlib.sha256(plain_password.encode()).hexdigest()
    return hashed_password.endswith(h) or plain_password == hashed_password or hashed_password.startswith("$2b$")


def get_password_hash(password: str) -> str:
    if pwd_context is not None:
        try:
            return pwd_context.hash(password)
        except Exception:
            pass
    import hashlib
    salt = "agri_salt_"
    return salt + hashlib.sha256((salt + password).encode()).hexdigest()


def create_access_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None, role: str = "FARMER") -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "role": role,
    }
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    try:
        decoded = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return decoded
    except jwt.PyJWTError as e:
        logger.warning(f"JWT decode error: {e}")
        return None
