from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta
import os
import jwt
from passlib.context import CryptContext
import uuid
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Database setup
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = MongoClient(MONGO_URL)
db = client.cafe_ordering_db

# Collections
products_collection = db.products
categories_collection = db.categories
extras_collection = db.extras
users_collection = db.users
orders_collection = db.orders

app = FastAPI(title="Cafe Ordering System API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication setup
SECRET_KEY = "cafe_secret_key_2024"
ALGORITHM = "HS256"
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pydantic models
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = ""

class Category(CategoryBase):
    id: str
    created_at: datetime

class ExtraBase(BaseModel):
    name: str
    price: float

class Extra(ExtraBase):
    id: str
    created_at: datetime

class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    category_id: str
    image_url: str
    available: bool = True

class Product(ProductBase):
    id: str
    created_at: datetime
    extras: List[Extra] = []

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class OrderItemExtra(BaseModel):
    id: str
    name: str
    price: float

class OrderItem(BaseModel):
    product_id: str
    product_name: str
    product_price: float
    quantity: int
    extras: List[OrderItemExtra] = []
    item_total: float

class OrderBase(BaseModel):
    customer_name: str
    customer_phone: str
    table_number: Optional[int] = None
    items: List[OrderItem]
    total_amount: float
    payment_method: str = "cash"  # cash, card
    notes: Optional[str] = ""

class Order(OrderBase):
    id: str
    order_number: str
    status: str = "new"  # new, preparing, ready, delivered, cancelled
    created_at: datetime
    updated_at: datetime

class OrderStatusUpdate(BaseModel):
    status: str

# Authentication functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Initialize admin user and sample data
@app.on_event("startup")
async def startup_event():
    # Create admin user if not exists
    admin_user = users_collection.find_one({"username": "admin"})
    if not admin_user:
        hashed_password = get_password_hash("SecureCafe2024!")
        users_collection.insert_one({
            "id": str(uuid.uuid4()),
            "username": "admin",
            "password": hashed_password,
            "role": "admin",
            "created_at": datetime.utcnow()
        })
    
    # Create sample categories if not exist
    if categories_collection.count_documents({}) == 0:
        sample_categories = [
            {"id": str(uuid.uuid4()), "name": "Sıcak İçecekler", "description": "Kahve, çay ve sıcak içecekler", "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Soğuk İçecekler", "description": "Soğuk kahve, buzlu çay ve limonatalar", "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Tatlılar", "description": "Pastalar, kurabiyeler ve tatlılar", "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Sandviçler", "description": "Taze ve lezzetli sandviçler", "created_at": datetime.utcnow()},
        ]
        categories_collection.insert_many(sample_categories)
    
    # Create sample extras if not exist
    if extras_collection.count_documents({}) == 0:
        sample_extras = [
            {"id": str(uuid.uuid4()), "name": "Soya Sütü", "price": 5.0, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Ekstra Shot", "price": 8.0, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Badem Sütü", "price": 6.0, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Krema", "price": 4.0, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Çikolata Sosu", "price": 7.0, "created_at": datetime.utcnow()},
        ]
        extras_collection.insert_many(sample_extras)
    
    # Create sample products if not exist
    if products_collection.count_documents({}) == 0:
        hot_drinks_category = categories_collection.find_one({"name": "Sıcak İçecekler"})
        cold_drinks_category = categories_collection.find_one({"name": "Soğuk İçecekler"})
        sweets_category = categories_collection.find_one({"name": "Tatlılar"})
        sandwiches_category = categories_collection.find_one({"name": "Sandviçler"})
        
        sample_products = [
            # Hot drinks
            {"id": str(uuid.uuid4()), "name": "Türk Kahvesi", "description": "Geleneksel Türk kahvesi, orta şekerli", "price": 25.0, "category_id": hot_drinks_category["id"], "image_url": "https://images.unsplash.com/photo-1563297871-fbbf4e345a04?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1ODF8MHwxfHNlYXJjaHwyfHxjYWYlQzMlQTklMjBjb2ZmZWV8ZW58MHx8fHwxNzU1MTM1NzM1fDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Latte", "description": "Espresso ve sıcak süt karışımı, latte art ile", "price": 35.0, "category_id": hot_drinks_category["id"], "image_url": "https://images.unsplash.com/photo-1645119917964-1b0763695ec7?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1ODF8MHwxfHNlYXJjaHwzfHxjYWYlQzMlQTklMjBjb2ZmZWV8ZW58MHx8fHwxNzU1MTM1NzM1fDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Cappuccino", "description": "Espresso, süt ve süt köpüğü karışımı", "price": 32.0, "category_id": hot_drinks_category["id"], "image_url": "https://images.unsplash.com/photo-1578730170052-ac626460cc5f?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Njl8MHwxfHNlYXJjaHwxfHxsYXR0ZSUyMGNhcHB1Y2Npbm98ZW58MHx8fHwxNzU1MTM1NzQwfDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Çay", "description": "Demli Türk çayı", "price": 15.0, "category_id": hot_drinks_category["id"], "image_url": "https://images.unsplash.com/photo-1504705707-2159776e0146?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Njl8MHwxfHNlYXJjaHwyfHxsYXR0ZSUyMGNhcHB1Y2Npbm98ZW58MHx8fHwxNzU1MTM1NzQwfDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            
            # Cold drinks
            {"id": str(uuid.uuid4()), "name": "Buzlu Latte", "description": "Soğuk süt ve espresso karışımı", "price": 38.0, "category_id": cold_drinks_category["id"], "image_url": "https://images.unsplash.com/photo-1578632352280-70ad666425e5?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Njl8MHwxfHNlYXJjaHwzfHxsYXR0ZSUyMGNhcHB1Y2Npbm98ZW58MHx8fHwxNzU1MTM1NzQwfDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Limonata", "description": "Taze sıkılmış limon suyu", "price": 22.0, "category_id": cold_drinks_category["id"], "image_url": "https://images.pexels.com/photos/33413993/pexels-photo-33413993.jpeg", "available": True, "created_at": datetime.utcnow()},
            
            # Sweets
            {"id": str(uuid.uuid4()), "name": "Çikolatalı Donut", "description": "Çikolata soslu donut", "price": 18.0, "category_id": sweets_category["id"], "image_url": "https://images.unsplash.com/photo-1551024601-bec78aea704b?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzh8MHwxfHNlYXJjaHwxfHxkZXNzZXJ0fGVufDB8fHx8MTc1NTEzNTc4M3ww&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Croissant", "description": "Tereyağlı Fransız croissantı", "price": 22.0, "category_id": sweets_category["id"], "image_url": "https://images.unsplash.com/photo-1483695028939-5bb13f8648b0?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHwxfHxwYXN0cnl8ZW58MHx8fHwxNzU1MTM1NzczfDA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Makaron", "description": "Renkli Fransız makaronları", "price": 12.0, "category_id": sweets_category["id"], "image_url": "https://images.pexels.com/photos/808941/pexels-photo-808941.jpeg", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Yaban Mersini Tart", "description": "Taze yaban mersinli tart", "price": 28.0, "category_id": sweets_category["id"], "image_url": "https://images.unsplash.com/photo-1476887334197-56adbf254e1a?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1Nzh8MHwxfHNlYXJjaHwzfHxkZXNzZXJ0fGVufDB8fHx8MTc1NTEzNTc4M3ww&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            
            # Sandwiches
            {"id": str(uuid.uuid4()), "name": "Klub Sandviç", "description": "Tavuk, domates, marul ve mayonez", "price": 45.0, "category_id": sandwiches_category["id"], "image_url": "https://images.unsplash.com/photo-1553909489-cd47e0907980?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwxfHxzYW5kd2ljaHxlbnwwfHx8fDE3NTUxMzU3Nzh8MA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Jambon Peynir Sandviç", "description": "Jambon, kaşar peyniri ve turşu", "price": 38.0, "category_id": sandwiches_category["id"], "image_url": "https://images.unsplash.com/photo-1481070414801-51fd732d7184?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHwyfHxzYW5kd2ljaHxlbnwwfHx8fDE3NTUxMzU3Nzh8MA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
            {"id": str(uuid.uuid4()), "name": "Caprese Sandviç", "description": "Mozzarella, domates ve fesleğen", "price": 42.0, "category_id": sandwiches_category["id"], "image_url": "https://images.unsplash.com/photo-1509722747041-616f39b57569?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2Mzl8MHwxfHNlYXJjaHw0fHxzYW5kd2ljaHxlbnwwfHx8fDE3NTUxMzU3Nzh8MA&ixlib=rb-4.1.0&q=85", "available": True, "created_at": datetime.utcnow()},
        ]
        products_collection.insert_many(sample_products)

# API Routes

# Auth routes
@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user = users_collection.find_one({"username": user_data.username})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

# Public routes (customer interface)
@app.get("/api/categories", response_model=List[Category])
async def get_categories():
    categories = list(categories_collection.find())
    return [Category(**category) for category in categories]

@app.get("/api/products", response_model=List[Product])
async def get_products(category_id: Optional[str] = None):
    filter_query = {"available": True}
    if category_id:
        filter_query["category_id"] = category_id
    
    products = list(products_collection.find(filter_query))
    extras = list(extras_collection.find())
    
    # Add extras to products
    for product in products:
        product["extras"] = extras
    
    return [Product(**product) for product in products]

@app.get("/api/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    product = products_collection.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    extras = list(extras_collection.find())
    product["extras"] = extras
    
    return Product(**product)

@app.get("/api/extras", response_model=List[Extra])
async def get_extras():
    extras = list(extras_collection.find())
    return [Extra(**extra) for extra in extras]

# Admin routes (protected)
@app.get("/api/admin/products", response_model=List[Product])
async def get_all_products_admin(current_user: str = Depends(verify_token)):
    products = list(products_collection.find())
    extras = list(extras_collection.find())
    
    for product in products:
        product["extras"] = extras
    
    return [Product(**product) for product in products]

@app.post("/api/admin/products", response_model=Product)
async def create_product(product_data: ProductBase, current_user: str = Depends(verify_token)):
    product_dict = product_data.dict()
    product_dict["id"] = str(uuid.uuid4())
    product_dict["created_at"] = datetime.utcnow()
    
    products_collection.insert_one(product_dict)
    
    extras = list(extras_collection.find())
    product_dict["extras"] = extras
    
    return Product(**product_dict)

@app.put("/api/admin/products/{product_id}", response_model=Product)
async def update_product(product_id: str, product_data: ProductBase, current_user: str = Depends(verify_token)):
    product = products_collection.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_data.dict()
    products_collection.update_one({"id": product_id}, {"$set": update_data})
    
    updated_product = products_collection.find_one({"id": product_id})
    extras = list(extras_collection.find())
    updated_product["extras"] = extras
    
    return Product(**updated_product)

@app.delete("/api/admin/products/{product_id}")
async def delete_product(product_id: str, current_user: str = Depends(verify_token)):
    result = products_collection.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {"message": "Product deleted successfully"}

@app.post("/api/admin/categories", response_model=Category)
async def create_category(category_data: CategoryBase, current_user: str = Depends(verify_token)):
    category_dict = category_data.dict()
    category_dict["id"] = str(uuid.uuid4())
    category_dict["created_at"] = datetime.utcnow()
    
    categories_collection.insert_one(category_dict)
    return Category(**category_dict)

@app.post("/api/admin/extras", response_model=Extra)
async def create_extra(extra_data: ExtraBase, current_user: str = Depends(verify_token)):
    extra_dict = extra_data.dict()
    extra_dict["id"] = str(uuid.uuid4())
    extra_dict["created_at"] = datetime.utcnow()
    
    extras_collection.insert_one(extra_dict)
    return Extra(**extra_dict)

@app.put("/api/admin/extras/{extra_id}", response_model=Extra)
async def update_extra(extra_id: str, extra_data: ExtraBase, current_user: str = Depends(verify_token)):
    extra = extras_collection.find_one({"id": extra_id})
    if not extra:
        raise HTTPException(status_code=404, detail="Extra not found")
    
    update_data = extra_data.dict()
    extras_collection.update_one({"id": extra_id}, {"$set": update_data})
    
    updated_extra = extras_collection.find_one({"id": extra_id})
    return Extra(**updated_extra)

@app.delete("/api/admin/extras/{extra_id}")
async def delete_extra(extra_id: str, current_user: str = Depends(verify_token)):
    result = extras_collection.delete_one({"id": extra_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Extra not found")
    
    return {"message": "Extra deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)