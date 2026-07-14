from typing import Annotated
from models import User
from sqlalchemy.orm import Session
from fastapi import  Depends, HTTPException,APIRouter
from security import tokencreation,verifytoken
from bsmod import (
    reguser,
    loginuser,
    forgetpass
)
from commonservice import (
    fundb,
    check_emails,
    check_usernames,
    hash_passwd,
    login
)

route=APIRouter(tags=["Users"])
@route.post("/signin")
async def register(db: Annotated[Session, Depends(fundb)], userinp: reguser):
    new_register = User(
        name=userinp.name,
        username=userinp.username,
        password=hash_passwd(userinp.password),
        contact=userinp.contact,
        emails=userinp.emails,
    )
    if not check_usernames(new_register.username, db):
        return "Username is already taken!"
    if not check_emails(new_register.emails, db):
        return "E-mail already registered!"
    db.add(new_register)
    db.commit()
    db.refresh(new_register)
    return "Registered successfully."


@route.post("/login_user")
async def loginusers(db: Annotated[Session, Depends(fundb)], usersinp: loginuser):
    # userinput = User(
    #     username=usersinp.username, password=hash_passwd(usersinp.password)
    # )
    # token=tokencreation(userinput)
    # print(token)
    user = db.query(User).filter(User.username == usersinp.username,User.password==hash_passwd(usersinp.password)).first()
    if login(usersinp.username, hash_passwd(usersinp.password), db):
        
        token=tokencreation(user)
        print(user.id)
        print(token)
        decode=verifytoken(token)
        print(decode)
        return "Login successful."
    
    raise HTTPException(status_code=404, detail="Username or password does not match!")


@route.put("/update_user")
async def update(
    db: Annotated[Session, Depends(fundb)],
    name: str,
    username: str,
    emails: str,
    contact: str,
):
    user = db.query(User).filter(User.emails == emails).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    user.name = name
    user.username = username
    user.contact = contact
    user.emails = emails
    db.commit()
    db.refresh(user)
    return "Updated successfully."


@route.put("/forget_password")
async def forget_password(
    db: Annotated[Session, Depends(fundb)], emails: str, einp: forgetpass):
    user = db.query(User).filter(User.emails == emails).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    user.password = hash_passwd(einp.password)
    db.commit()
    db.refresh(user)
    return "Password updated successfully."

@route.delete("/delete_user")
async def delete_user(db: Annotated[Session, Depends(fundb)], id: int):
    users = db.query(User).filter(User.id == id).first()
    if not users:
        raise HTTPException(status_code=404, detail="User not registered.")
    db.delete(users)
    db.commit()
    return "Deleted successfully."

@route.get("/User")
async def userdisplay(db: Annotated[Session, Depends(fundb)], id:int):
    user=db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user