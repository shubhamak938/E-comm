from database import base
from sqlalchemy import Column,String,Integer,FLOAT,Boolean,ForeignKey,DateTime,func,Enum
from sqlalchemy.orm import relationship
import enum



class User_role(str,enum.Enum):
    ADMIN="admin"
    CUSTOMER="customer" 
    VENDOR="vendor"

class Orderstatus(str,enum.Enum):
    PENDING="pending"
    PAID="paid"
    SHIPPED="shipped"
    DELIVERED="delivered"
    CANCELLED="cancelled"

class Paymentstatus(str,enum.Enum):
    INITIATED="initiated"
    SUCCESS="success"
    FAILED="failed"

class Prouct_availability(str,enum.Enum):
    IN_STOCK="in_stock"
    OUT_OF_STOCK="out_of_stock"


class Timestampmixin:
    created_at=Column(DateTime(timezone=True),server_default=func.now())
    updated_at=Column(DateTime(timezone=True),onupdate=func.now())
    is_deleted=Column(Boolean,default=False)



class User(base,Timestampmixin):
    __tablename__='Users'
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(250))
    username=Column(String(250),unique=True)
    password=Column(String(250))
    contact=Column(String(250))
    emails=Column(String(250),unique=True)
    role=Column(Enum(User_role),default=User_role.CUSTOMER)

    addresses=relationship("Address",back_populates="user")
    order=relationship("Order",back_populates="user")
    carts=relationship("Cart",uselist=False,back_populates="user")


class Address(base,Timestampmixin):
    __tablename__='Addresses'
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("Users.id"))
    address1=Column(String(250))
    address2=Column(String(250))
    country=Column(String(250))
    pincode=Column(String(250))
    city=Column(String(250))
    district=Column(String(250))
    state=Column(String(250))

    user=relationship("User",back_populates="addresses")


class Category(base,Timestampmixin):
    __tablename__='Categories'
    id=Column(Integer,primary_key=True,index=True)
    category_name=Column(String(250),unique=True,nullable=False)

    sub_categories=relationship("Sub_cat",back_populates="categories")


class Sub_cat(base, Timestampmixin):
    __tablename__='Sub_categories'
    id=Column(Integer,primary_key=True,index=True)
    category_id=Column(Integer,ForeignKey('Categories.id'))
    sub_category_name=Column(String(250),unique=True)

    categories=relationship("Category",back_populates="sub_categories")
    product=relationship("Product",back_populates="sub_categories")


class Product(base,Timestampmixin):
    __tablename__='Products'
    id=Column(Integer,primary_key=True,index=True)
    sub_categories_id=Column(Integer,ForeignKey("Sub_categories.id"))
    product_name=Column(String(250))
    cover_image=Column(String(250))
    description=Column(String(250))

    sub_categories=relationship("Sub_cat",back_populates="product")
    product_sku=relationship("Productsku",back_populates="product")
    order_detail=relationship("Order_details",back_populates="product")
    cart_item=relationship("Cart_Item",back_populates="product")

class Productsku_Images(base,Timestampmixin):
    __tablename__='Product_images'
    id=Column(Integer,primary_key=True,index=True)
    productsku_id=Column(Integer,ForeignKey("Products_sku.id"))
    image_path=Column(String(250))

    product_sku=relationship("Productsku",back_populates="images")

class Productsku(base, Timestampmixin):
    __tablename__='Products_sku'
    id=Column(Integer,primary_key=True,index=True)
    pro_id=Column(Integer,ForeignKey("Products.id"))
    sku_code=Column(String(250),unique=True)
    product_name=Column(String(250))
    product_size=Column(String(250))
    product_color=Column(String(250))
    product_material=Column(String(250))
    images=Column(String(250))
    inventory_quantity=Column(Integer)
    warehouse_location=Column(String(250))
    price=Column(FLOAT)

    product=relationship("Product",back_populates="product_sku")
    images=relationship("Productsku_Images",back_populates="product_sku")

class Cart(base,Timestampmixin):
    __tablename__='Carts'
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("Users.id"))

    user=relationship("User",back_populates="carts")
    cart_item=relationship("Cart_Item",back_populates="carts")

class Cart_Item(base,Timestampmixin):
    __tablename__='Cart_items'
    id=Column(Integer,primary_key=True,index=True)
    cart_id=Column(Integer,ForeignKey("Carts.id"))
    product_id=Column(Integer,ForeignKey("Products.id"))

    product=relationship("Product",back_populates="cart_item")
    carts=relationship("Cart",back_populates="cart_item")

class Order(base,Timestampmixin):
    __tablename__='Orders'
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("Users.id"))
    status=Column(Enum(Orderstatus),default=Orderstatus.PENDING)
    total_amount=Column(FLOAT)

    user=relationship("User",back_populates="order")
    order_detail=relationship("Order_details",back_populates="order")

class Order_details(base, Timestampmixin):
    __tablename__='Order_Detail'
    id=Column(Integer,primary_key=True,index=True)
    order_id=Column(Integer,ForeignKey("Orders.id"))
    product_id=Column(Integer,ForeignKey("Products.id"))
    quantity=Column(String(250))

    order=relationship("Order",back_populates="order_detail")
    product=relationship("Product",back_populates="order_detail")

