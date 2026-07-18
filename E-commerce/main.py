from typing import Annotated,List
from database import engine
import models
from models import User, Category, Sub_cat, Address, Product, Productsku, Cart,Cart_Item,Order,Order_details
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException,UploadFile,File
from security import tokencreation,verifytoken
from bsmod import (
    reguser,
    loginuser,
    categoryentry,
    sub_category,
    address,
    forgetpass,
    updateaddress,
    products,
    updateprod,
    product_sku,
    update_sku,
    CartCreate,
    CartItemCreate,
    CartItemUpdate,
    OrderCreate,
    OrderUpdate,
    OrderDetailCreate,
    OrderDetailUpdate
)
from commonservice import (
    fundb,
    check_emails,
    check_usernames,
    hash_passwd,
    pindetail,
    productuniquename,
    login,
    uniquename,
    removespace,
    useraddverify,
    subcatuniquename,
)
from apis.users import route as usersRouter
from apis.addresses import route as addressRouter
from apis.categories import app as categoryRouter
from apis.sub_cat import app as sub_categoriesRouter
from apis.product import app as productRouter
app = FastAPI()

models.base.metadata.create_all(bind=engine)


app.include_router(usersRouter)
app.include_router(addressRouter)
app.include_router(categoryRouter)
app.include_router(sub_categoriesRouter)
app.include_router(productRouter)




@app.post("/regsku")
async def productsku(db: Annotated[Session, Depends(fundb)], skuinp: product_sku):
    regsku = Productsku(
        pro_id=skuinp.product_id,
        sku_code=skuinp.sku_code,
        product_name=skuinp.product_name,
        product_size=skuinp.product_size,
        product_color=skuinp.product_color,
        product_material=skuinp.product_material,
        images=skuinp.images,
        inventory_quantity=skuinp.inventory_quantity,
        warehouse_location=skuinp.warehouse_location,
        price=skuinp.price,
    )
    product_exist = db.query(Product).filter(Product.id == regsku.pro_id).first()
    sku_code_exist = (
        db.query(Productsku).filter(Productsku.sku_code == regsku.sku_code).first()
    )
    if not product_exist:
        raise HTTPException(status_code=400, detail="Product_ID not found.")
    if sku_code_exist:
        raise HTTPException(status_code=404, detail="Code already Exists")

    db.add(regsku)
    db.commit()
    db.refresh(regsku)
    return "Sku uploaded succesfully"

@app.put("/update_pro_sku/{id}")
async def update(db:Annotated[Session,Depends(fundb)],id:int,skuinp:update_sku):
    proskuexist=db.query(Productsku).filter(Productsku.id==id).first()
    if not proskuexist:
        raise HTTPException(status_code=404, detail="product_sku not exist")
    proskuexist.product_name=skuinp.product_name
    proskuexist.product_size=skuinp.product_size
    proskuexist.product_color=skuinp.product_color
    proskuexist.product_material=skuinp.product_material
    proskuexist.images=skuinp.images
    proskuexist.inventory_quantity=skuinp.inventory_quantity
    proskuexist.warehouse_location=skuinp.warehouse_location
    proskuexist.price=skuinp.price
    db.commit()
    db.refresh(proskuexist)
    return "Product_sku updated succesfully"

@app.delete("/delete_sku/{id}")
async def delete_sku(db:Annotated[Session,Depends(fundb)],id:int):
    product_sku_delete=db.query(Productsku).filter(Productsku.id==id).first()
    if not product_sku_delete:
        raise HTTPException(status_code=404, detail="Product_sku not exist")
    db.delete(product_sku_delete)
    db.commit()
    return "Deleted Successfully"

@app.get("/product_sku/{id}")
async def productdisplay(db: Annotated[Session, Depends(fundb)], id:int):
    productsku=db.query(Productsku).filter(Productsku.id == id).first()
    if not productsku:
        raise HTTPException(status_code=404, detail="Productsku not found")
    return productsku


#---------------------------------------------Cart--------------------------------------------


@app.get("/cart/{id}")
async def get_cart(db: Annotated[Session, Depends(fundb)], id: int):
    cart = db.query(Cart).filter(Cart.id == id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found.")
    return cart


@app.post("/cart")
async def create_cart(db: Annotated[Session, Depends(fundb)], cart_in: CartCreate):
    user_exists = db.query(User).filter(User.id == cart_in.user_id).first()
    if not user_exists:
        raise HTTPException(status_code=400, detail="User not found.")
    new_cart = Cart(user_id=cart_in.user_id)
    db.add(new_cart)
    db.commit()
    db.refresh(new_cart)
    return "Cart created successfully."


@app.put("/cart/{id}")
async def update_cart(db: Annotated[Session, Depends(fundb)], id: int, cart_in: CartCreate):
    cart = db.query(Cart).filter(Cart.id == id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found.")
    user_exists = db.query(User).filter(User.id == cart_in.user_id).first()
    if not user_exists:
        raise HTTPException(status_code=400, detail="User not found.")
    cart.user_id = cart_in.user_id
    db.commit()
    db.refresh(cart)
    return "Cart updated successfully."


@app.delete("/cart/{id}")
async def delete_cart(db: Annotated[Session, Depends(fundb)], id: int):
    cart = db.query(Cart).filter(Cart.id == id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found.")
    db.delete(cart)
    db.commit()
    return "Cart deleted successfully."



#------------------------------------------- CART ITEM---------------------------------------------


@app.get("/cart_item/{id}")
async def get_cart_item(db: Annotated[Session, Depends(fundb)], id: int):
    item = db.query(Cart_Item).filter(Cart_Item.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    return item


@app.post("/cart_item")
async def create_cart_item(db: Annotated[Session, Depends(fundb)], item_in: CartItemCreate):
    cart_exists = db.query(Cart).filter(Cart.id == item_in.cart_id).first()
    if not cart_exists:
        raise HTTPException(status_code=400, detail="Cart not found.")
    product_exists = db.query(Product).filter(Product.id == item_in.product_id).first()
    if not product_exists:
        raise HTTPException(status_code=400, detail="Product not found.")
    new_item = Cart_Item(cart_id=item_in.cart_id, product_id=item_in.product_id)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return "Cart item added successfully."


@app.put("/cart_item/{id}")
async def update_cart_item(db: Annotated[Session, Depends(fundb)], id: int, item_in: CartItemUpdate):
    item = db.query(Cart_Item).filter(Cart_Item.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    product_exists = db.query(Product).filter(Product.id == item_in.product_id).first()
    if not product_exists:
        raise HTTPException(status_code=400, detail="Product not found.")
    item.product_id = item_in.product_id
    db.commit()
    db.refresh(item)
    return "Cart item updated successfully."


@app.delete("/cart_item/{id}")
async def delete_cart_item(db: Annotated[Session, Depends(fundb)], id: int):
    item = db.query(Cart_Item).filter(Cart_Item.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    db.delete(item)
    db.commit()
    return "Cart item deleted successfully."



#----------------------------------- ORDER -----------------------------------------

@app.get("/order/{id}")
async def get_order(db: Annotated[Session, Depends(fundb)], id: int):
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


@app.post("/order")
async def create_order(db: Annotated[Session, Depends(fundb)], order_in: OrderCreate):
    user_exists = db.query(User).filter(User.id == order_in.user_id).first()
    if not user_exists:
        raise HTTPException(status_code=400, detail="User not found.")
    new_order = Order(
        user_id=order_in.user_id,
        total_amount=order_in.total_amount,
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return "Order created successfully."


@app.put("/order/{id}")
async def update_order(db: Annotated[Session, Depends(fundb)], id: int, order_in: OrderUpdate):
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    order.status = order_in.status
    order.total_amount = order_in.total_amount
    db.commit()
    db.refresh(order)
    return "Order updated successfully."


@app.delete("/order/{id}")
async def delete_order(db: Annotated[Session, Depends(fundb)], id: int):
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    db.delete(order)
    db.commit()
    return "Order deleted successfully."



#---------------------- ORDER DETAIL-------------------------------


@app.get("/order_detail/{id}")
async def get_order_detail(db: Annotated[Session, Depends(fundb)], id: int):
    detail = db.query(Order_details).filter(Order_details.id == id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Order detail not found.")
    return detail


@app.post("/order_detail")
async def create_order_detail(db: Annotated[Session, Depends(fundb)], detail_in: OrderDetailCreate):
    order_exists = db.query(Order).filter(Order.id == detail_in.order_id).first()
    if not order_exists:
        raise HTTPException(status_code=400, detail="Order not found.")
    product_exists = db.query(Product).filter(Product.id == detail_in.product_id).first()
    if not product_exists:
        raise HTTPException(status_code=400, detail="Product not found.")
    new_detail = Order_details(
        order_id=detail_in.order_id,
        product_id=detail_in.product_id,
        quantity=detail_in.quantity,
    )
    db.add(new_detail)
    db.commit()
    db.refresh(new_detail)
    return "Order detail added successfully."


@app.put("/order_detail/{id}")
async def update_order_detail(db: Annotated[Session, Depends(fundb)], id: int, detail_in: OrderDetailUpdate):
    detail = db.query(Order_details).filter(Order_details.id == id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Order detail not found.")
    detail.quantity = detail_in.quantity
    db.commit()
    db.refresh(detail)
    return "Order detail updated successfully."


@app.delete("/order_detail/{id}")
async def delete_order_detail(db: Annotated[Session, Depends(fundb)], id: int):
    detail = db.query(Order_details).filter(Order_details.id == id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Order detail not found.")
    db.delete(detail)
    db.commit()
    return "Order detail deleted successfully."


