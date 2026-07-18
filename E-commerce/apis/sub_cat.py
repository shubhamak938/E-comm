from typing import Annotated
from models import Sub_cat
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from bsmod import (
    sub_category
)
from commonservice import(
    fundb,
    removespace,
    subcatuniquename
)
app=APIRouter(tags=["Sub_Category"])




@app.post("/sub_category")
async def subcategory(db: Annotated[Session, Depends(fundb)], subinp: sub_category):
    new_subcategory = Sub_cat(
        category_id=subinp.category_id,
        sub_category_name=removespace(subinp.sub_category_name.capitalize()),
    )
    if not subcatuniquename(new_subcategory.sub_category_name, db):
        raise HTTPException(status_code=400, detail="Already registered!")
    db.add(new_subcategory)
    db.commit()
    db.refresh(new_subcategory)
    return "Sub-category registered."

@app.put("/update_subcategory/{id}")
async def update_sub(
    db:Annotated[Session,Depends(fundb)],id:int,category_id:int,sub_category_name:str):
    subcat=db.query(Sub_cat).filter(Sub_cat.id==id).first()
    if not subcat:
        raise HTTPException(status_code=404, detail="Subcat not found")
    subcat.category_id=category_id
    subcat.sub_category_name=removespace(sub_category_name.capitalize())
    db.commit()
    db.refresh(subcat)
    return "update successfully"

@app.delete("/delete_subcategory/{id}")
async def delete_subcategory(db:Annotated[Session,Depends(fundb)],id:int):
    subcategory=db.query(Sub_cat).filter(Sub_cat.id==id).first()
    if not subcategory:
        raise HTTPException(status_code=404, detail="subcategory not exist")
    db.delete(subcategory)
    db.commit()
    return "Deleted Successfully"


@app.get("/subcat_display/{category_id}")
async def displaysubcat(db: Annotated[Session, Depends(fundb)], category_id: int):
    return db.query(Sub_cat).filter(Sub_cat.category_id == category_id).all()