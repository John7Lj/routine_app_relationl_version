"""  here jwt , password hashing and other utils functions """



import jwt
import bcrypt
from datetime import datetime, timedelta
from src.database.config import settings
import uuid
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
# hash the password

def hash_password(password):
    salt = bcrypt.gensalt(rounds=15)
    password_hash= bcrypt.hashpw(password.encode('utf-8'), salt)
    return password_hash.decode('utf-8')


# verify the password
def verify_password(password, hashed_password):
    password = password.encode('utf-8')
    hashed_password = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password, hashed_password)
 


# encoding the access token and refresh token

def encode_token(user_data:dict,expires_in: int = 15, is_refresh: bool = False):
    payload = {
        "user_data": user_data,
        "jti" : str(uuid.uuid4()),
        "exp": datetime.utcnow() + timedelta(minutes=expires_in),
        "is_refresh": is_refresh
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)



def decode_token(token:str):
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
   


def url_encoding(email:str)->str:
    id = uuid.uuid4()
    data={"email": email, "id": str(id)}
    serializer = URLSafeTimedSerializer(secret_key=settings.email_secret_key
    , salt=settings.email_salt)
    return serializer.dumps(data)


def url_decoding(token:str,max_age: int = 3600)->dict:
    serializer = URLSafeTimedSerializer(secret_key=settings.email_secret_key
    , salt=settings.email_salt)
    try:
        return serializer.loads(token,max_age=max_age)
    except SignatureExpired:
        return None
    except BadSignature:
        return None
    except Exception as e:
        return None