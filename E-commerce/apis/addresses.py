from fastapi import APIRouter,HTTPException,Depends
from typing import Annotated
from models import Address
from bsmod import (
    address,
    updateaddress
)
from commonservice import (
    fundb,
    pindetail,
    useraddverify
)
from sqlalchemy.orm import Session
route =APIRouter(tags=["Adresses"])


@route.post("/user_address")
async def addressess(db: Annotated[Session, Depends(fundb)], addinp: address):
    if not useraddverify(addinp.user_id, db):
        raise HTTPException(status_code=400, detail="Invalid user.")
    getinfo = pindetail(addinp.pincode, addinp.country)
    new_address = Address(
        user_id=addinp.user_id,
        address1=addinp.address1,
        address2=addinp.address2,
        country=addinp.country.capitalize(),
        pincode=addinp.pincode,
        city=getinfo["place_name"],
        district=getinfo["county_name"],
        state=getinfo["state_name"],
    )
    db.add(new_address)
    db.commit()
    db.refresh(new_address)
    return "Address saved successfully."


@route.put("/update_address")
async def update_address(
    db: Annotated[Session, Depends(fundb)], id: int, addinp: updateaddress
):
    user = db.query(Address).filter(Address.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Address not found.")
    user.address1 = addinp.address1
    user.address2 = addinp.address2
    user.city = addinp.city
    db.commit()
    db.refresh(user)
    return "Address updated successfully."


@route.delete("/delete_address")
async def delete_address(db: Annotated[Session, Depends(fundb)], id: int):
    addr = db.query(Address).filter(Address.id == id).first()
    if not addr:
        raise HTTPException(status_code=404, detail="Address not registered.")
    db.delete(addr)
    db.commit()
    return "Deleted successfully."

@route.get("/adresses")
async def addressdisplay(db: Annotated[Session, Depends(fundb)], id:int):
    adress=db.query(Address).filter(Address.id == id).first()
    if not adress:
        raise HTTPException(status_code=404, detail="Address not found")
    return adress