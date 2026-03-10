from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List
import os
import shutil
from fastapi.responses import FileResponse

app = FastAPI()

IMAGE_DIR = "images"
os.makedirs(IMAGE_DIR, exist_ok=True)


class Product(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None


db_products = {}
current_id = 1


# A
@app.post("/product", response_model=Product)
def create_product(product: Product):
    global current_id
    new_product = Product(
        id=current_id,
        name=product.name,
        description=product.description,
        icon=None
    )
    db_products[current_id] = new_product
    current_id += 1
    return new_product

@app.get("/product/{product_id}", response_model=Product)
def get_product(product_id: int):
    if product_id not in db_products:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_products[product_id]

@app.put("/product/{product_id}", response_model=Product)
def update_product(product_id: int, product: Product):
    if product_id not in db_products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    existing_product = db_products[product_id]
    
    if product.name is not None:
        existing_product.name = product.name
    if product.description is not None:
        existing_product.description = product.description
        
    return existing_product

@app.delete("/product/{product_id}", response_model=Product)
def delete_product(product_id: int):
    if product_id not in db_products:
        raise HTTPException(status_code=404, detail="Product not found")
    deleted_product = db_products.pop(product_id)
    return deleted_product

@app.get("/products", response_model=List[Product])
def get_all_products():
    return list(db_products.values())


# В
@app.post("/product/{product_id}/image")
def upload_image(product_id: int, file: UploadFile = File(...)):
    if product_id not in db_products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    file_path = f"{IMAGE_DIR}/product_{product_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    db_products[product_id].icon = file_path
    
    return {"message": "Image uploaded successfully", "icon_path": file_path}

@app.get("/product/{product_id}/image")
def get_image(product_id: int):
    if product_id not in db_products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = db_products[product_id]
    if not product.icon or not os.path.exists(product.icon):
        raise HTTPException(status_code=404, detail="Image not found for this product")
    
    return FileResponse(product.icon)