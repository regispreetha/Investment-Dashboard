"""
Security utilities for encryption and authentication
"""
from cryptography.fernet import Fernet
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import json
import base64
from backend.config.settings import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


class CredentialEncryption:
    """Encrypt and decrypt sensitive credentials"""

    def __init__(self):
        # In production, load this from environment variable
        # Generate key with: Fernet.generate_key()
        try:
            self.cipher = Fernet(settings.ENCRYPTION_KEY.encode())
        except Exception:
            # Generate a key if not provided (for development only)
            self.cipher = Fernet(Fernet.generate_key())

    def encrypt_credentials(self, credentials: dict) -> str:
        """Encrypt credentials dictionary to string"""
        json_str = json.dumps(credentials)
        encrypted = self.cipher.encrypt(json_str.encode())
        return base64.b64encode(encrypted).decode()

    def decrypt_credentials(self, encrypted_str: str) -> dict:
        """Decrypt string to credentials dictionary"""
        try:
            encrypted = base64.b64decode(encrypted_str.encode())
            decrypted = self.cipher.decrypt(encrypted)
            return json.loads(decrypted.decode())
        except Exception as e:
            raise ValueError(f"Failed to decrypt credentials: {str(e)}")


# Global instance
credential_encryption = CredentialEncryption()
