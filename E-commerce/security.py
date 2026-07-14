import jwt
from datetime import datetime,timedelta,timezone
from functools import wraps

def tokencreation(userinfo):
    SECRET_KEY="4l2PiQjggnIX/1e9nM+DlFQII73T12XGg3cCvHY+2XU="
    ALGORITHM="HS256"

    tempobj=(
        userinfo.id,
        userinfo.username,
        userinfo.name
    )
    tokenobj={
        "iss":"E-commerce",
        "sub":str(tempobj),
        "exp":datetime.now(timezone.utc)+timedelta(minutes=30),
        "iat":datetime.now(timezone.utc)
    }
    token=jwt.encode(tokenobj,SECRET_KEY,algorithm=ALGORITHM)
    return token



def verifytoken(token):
    SECRET_KEY="4l2PiQjggnIX/1e9nM+DlFQII73T12XGg3cCvHY+2XU="
    ALGORITHM="HS256"
    decodeobj=jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
    
    return decodeobj

# def required_jwt(func):
#     wraps(func)
#     def wrapper():
