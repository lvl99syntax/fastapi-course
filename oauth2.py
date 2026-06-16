from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException
import schemas
from fastapi.security import OAuth2PasswordBearer
from config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl = 'login')

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

#This function receives the information we want inside the JWT Token payload
#Also creates the signature with payload and secret key
def create_access_token(data : dict):
    payload = data.copy()

    expire = datetime.utcnow() + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
    payload.update({"exp" : expire})

    encoded_jwt_token = jwt.encode(payload, SECRET_KEY, algorithm = ALGORITHM)

    return encoded_jwt_token

def verify_access_token(token : str, credentials_exception):

    # Try block is used to catch any JWT error like:
    # Expired token
    # Modified token
    # Wrong secret key
    # Invalid token format
    try: 
        decoded_jwt_token = jwt.decode(token, SECRET_KEY, algorithms = [ALGORITHM])

        print(decoded_jwt_token)

        id : str = decoded_jwt_token.get("user_id")
        print("ID =", id)

        if id is None:
            raise credentials_exception
        
        token_data = schemas.TokenData(id = id)
    
    except JWTError as e:
        print("JWT Error:", e)
        raise credentials_exception
    
    return token_data
    
def get_current_user(token : str = Depends(oauth2_scheme)):

    credentials_exception = HTTPException (
        status_code = 403,
        detail = "Cound not validate credentials",
        headers = {"WWW-Authenticate" : "Bearer"}
    )

    return verify_access_token(token, credentials_exception)