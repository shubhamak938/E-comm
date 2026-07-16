from typing import Annotated
from models import Category
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from bsmod import (
    categoryentry
)
from commonservice import (
    fundb,
    uniquename,
    removespace
)
app = APIRouter(tags=["Category"])




@app.post("/category_name")
async def category(db: Annotated[Session, Depends(fundb)], catinp: categoryentry):
    new_category = Category(category_name=removespace(catinp.category_name.capitalize()))
    if not uniquename(new_category.category_name, db):
        raise HTTPException(status_code=400, detail="Category already registered!")
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return "Category registered."

@app.put("/update_category/{id}")
async def updatecategory(db:Annotated[Session,Depends(fundb)],id:int,category_name:str):
    category=db.query(Category).filter(Category.id==id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    category.name=removespace(category_name.capitalize())
    db.commit()
    db.refresh(category)
    return "updated successfully"

@app.delete("/delete_category/{id}")
async def delete_category(db:Annotated[Session,Depends(fundb)],id:int):
    category=db.query(Category).filter(Category.id==id).first()
    if not category:
        raise HTTPException(status_code=404, detail="category not exist")
    db.delete(category)
    db.commit()
    return "Deleted Successfully"


@app.get("/category")
async def categorydisplay(
    db: Annotated[Session, Depends(fundb)], catinp: categoryentry):
    category_name = catinp.category_name.capitalize()
    return db.query(Category).filter(Category.category_name == category_name).first()