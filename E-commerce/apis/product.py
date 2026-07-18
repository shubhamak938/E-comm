from typing import Annotated
from models import Product,Sub_cat
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, UploadFile ,File
from bsmod import (
    products,
    updateprod
)
from commonservice import (
    fundb,
    productuniquename,
)
app= APIRouter(tags=(["Products"]))


@app.post("/reg_product")
async def product(db: Annotated[Session, Depends(fundb)], proint: products,Files:UploadFile=File(...)):
    reg_pro = Product(
        sub_categories_id=proint.sub_categories_id,
        product_name=proint.product_name.capitalize(),
        description=proint.description,
    )
    sub_cat_exists = (
        db.query(Sub_cat).filter(Sub_cat.id == reg_pro.sub_categories_id).first()
    )
    if not sub_cat_exists:
        raise HTTPException(status_code=400, detail="Sub-category ID not found.")
    if not productuniquename(reg_pro.product_name, db):
        raise HTTPException(status_code=400, detail="Product already registered.")
    db.add(reg_pro)
    db.commit()
    db.refresh(reg_pro)
    return "Product registered successfully."


@app.put("/update_product/{id}")
async def updatepro(
    db: Annotated[Session, Depends(fundb)], id: int, proint: updateprod):
    exist_product = db.query(Product).filter(Product.id == id).first()
    if not exist_product:
        raise HTTPException(status_code=404, detail="Product not found.")
    exist_product.cover_image = proint.cover_image
    exist_product.description = proint.description
    db.commit()
    db.refresh(exist_product)
    return "Updated successfully."


@app.delete("/deleteproduct/{id}")
async def deleteproduct(db: Annotated[Session, Depends(fundb)], id: int):
    product_to_delete = db.query(Product).filter(Product.id == id).first()
    if not product_to_delete:
        raise HTTPException(status_code=404, detail="Product not found.")
    db.delete(product_to_delete)
    db.commit()
    return "Deleted successfully."

@app.get("/product/{id}")
async def productdisplay(db: Annotated[Session, Depends(fundb)], id:int):
    product=db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product