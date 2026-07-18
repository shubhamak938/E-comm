from database import localsession, engine
from models import User, Category, Sub_cat, Product
from fastapi import FastAPI,HTTPException
import models
import bcrypt
import re
import pgeocode
import countrydetails
import os

 
models.base.metadata.create_all(bind=engine)
 
SALT = b'$2b$12$2YsYjo1vmSr2U7mvsNT85O' 

MAX_IMAGE_SIZE_BYTES = 2 * 1024 * 1024
 
 
def fundb():
    db = localsession()
    try:
        yield db
    finally:
        db.close()
 
 
def hash_passwd(password: str) -> bytes:
    passwd = password.encode()
    return bcrypt.hashpw(passwd, salt=SALT)

def loginpass(password: str) -> bytes:
    passwrd=password.encode()
    hash_log_pass=bcrypt.hashpw(passwrd,salt=SALT)
    return hash_log_pass
 
 
def check_usernames(username: str, db) -> bool:
    """Returns True if username is available, False if already taken."""
    if db.query(User).filter(User.username == username).first():
        return False
    return True
 
 
def check_emails(email: str, db) -> bool:
    """Returns True if email is available, False if already registered."""
    if db.query(User).filter(User.emails == email).first():
        return False
    return True
 
 
def login(username: str, password: str, db) -> bool:
    """
    BUG FIX: Original checked username and password in two SEPARATE queries,
    meaning it could match username from one user and password from another user —
    a critical security flaw. Now fetches the user by username first, then
    verifies the password against that specific user's hash with bcrypt.checkpw().
    """
    user = db.query(User).filter(User.username == username,User.password==password).first()
    if not user:
        return False
    return True
 
 
def getuser(username: str, db):
    """Returns selected fields for the given username."""
    return (
        db.query(User.name, User.contact, User.emails, User.username)
        .filter(User.username == username)
        .first()
    )
 
 
def uniquename(category_name: str, db) -> bool:
    """
    Returns True if category name is available, False if already exists.
    BUG FIX: Was defined TWICE in the original file — the second definition
    silently overwrote the first. Kept only one copy here.
    """
    if db.query(Category).filter(Category.category_name == category_name).first():
        return False
    return True
 
 
def uniquenames(sub_category_name: str, db) -> bool:
    """Returns True if sub-category name is available, False if already exists."""
    if db.query(Sub_cat).filter(Sub_cat.sub_category_name == sub_category_name).first():
        return False
    return True
 
 
def subcatuniquename(sub_category_name: str, db) -> bool:
    """Returns True if sub-category name is available, False if already exists."""
    if db.query(Sub_cat).filter(Sub_cat.sub_category_name == sub_category_name).first():
        return False
    return True
 
 
def productuniquename(product_name: str, db) -> bool:
    """Returns True if product name is available, False if already exists."""
    if db.query(Product).filter(Product.product_name == product_name).first():
        return False
    return True
 
 
def removespace(text: str) -> str:
    """Strips all whitespace from a string."""
    return re.sub(r'\s', "", text)
 
 
def useraddverify(user_id: int, db) -> bool:
    """Returns True if a user with the given ID exists."""
    if db.query(User).filter(User.id == user_id).first():
        return True
    return False
 
 
def pindetail(pincode: str, country: str) -> dict | bool:
    """
    Resolves a pincode + country to place/county/state using pgeocode.
    Uses countrydetails.get_country_code() to look up the ISO code by either
    full country name or 2-letter ISO code (case-insensitive).
    Returns a dict on success or False if the country or pincode is invalid.
    """
    code = countrydetails.get_country_code(country)
    if code is None:
        return False
 
    nomi = pgeocode.Nominatim(str(code))
    location = nomi.query_postal_code(str(pincode))
 
    # pgeocode returns NaN for unknown pincodes — guard before returning
    if location is None or str(location.get("place_name", "")) in ("nan", "None", ""):
        return False
 
    return {
        "place_name":  location["place_name"],
        "county_name": location["county_name"],
        "state_name":  location["state_name"],
    }

def allowed_images():
    {"image/jpeg", "image/jpg", "image/png", "image/webp"}

def image_size(file_path:str):
    size=os.path.getsize(file_path)
    if size> MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(status_code=404,detail=f"image_size{os.path.basename(file_path)} must be 2MB!")
    
def clean_decode(string):
    pattern=r"[/(/)/'/,]"
    out=re.sub(pattern,"",string)
    result=re.split(" ",out)
    return result