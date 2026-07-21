from fastapi import depends , HTTPException, status
from fastapi.security import OAuth2PasswordBearer   
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from core.security import decode_access_token
from db.database import get_db
from models.user import User

outh2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = depends(outh2_scheme), db: Session = depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user