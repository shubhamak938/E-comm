from pydantic import BaseModel, EmailStr
from models import Orderstatus


class reguser(BaseModel):
    name: str
    username: str
    password: str
    contact: str
    emails: EmailStr
    role: str


class loginuser(BaseModel):
    username: str
    password: str


class forgetpass(BaseModel):
    password: str


class categoryentry(BaseModel):
    category_name: str


class sub_category(BaseModel):
    category_id: int
    sub_category_name: str


class getsub(BaseModel):
    category_id: int


class address(BaseModel):
    user_id: int
    address1: str
    address2: str
    country: str
    pincode: str
    city: str
    district: str
    state: str


class updateaddress(BaseModel):
    address1: str
    address2: str
    city: str


class products(BaseModel):
    sub_categories_id: int
    product_name: str
    description: str


class updateprod(BaseModel):
    cover_image: str
    description: str


class product_sku(BaseModel):
    product_id: str
    sku_code: str
    product_name: str
    product_size: str
    product_color: str
    product_material: str
    images: str
    inventory_quantity: str
    warehouse_location: str
    price: float

class update_sku(BaseModel):
    product_name:str
    product_size:str
    product_color: str
    product_material: str
    images: str
    inventory_quantity:str
    warehouse_location: str
    price: float

class CartCreate(BaseModel):
    user_id: int

class CartItemCreate(BaseModel):
    cart_id: int
    product_id: int

class CartItemUpdate(BaseModel):
    product_id: int

class OrderCreate(BaseModel):
    user_id: int
    total_amount: float

class OrderUpdate(BaseModel):
    status: Orderstatus
    total_amount: float

class OrderDetailCreate(BaseModel):
    order_id: int
    product_id: int
    quantity: str

class OrderDetailUpdate(BaseModel):
    quantity: str

