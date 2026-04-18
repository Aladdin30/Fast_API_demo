from fastapi import FastAPI, Depends, HTTPException
from models import Product
from detabase import session, engine
import database_sql
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

database_sql.Base.metadata.create_all(bind=engine)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "welcome"}

# ✅ Get all
@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    return db.query(database_sql.Product).all()

# ✅ Get by id
@app.get("/products/{id}")
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(database_sql.Product).filter(database_sql.Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

# ✅ Create
@app.post("/products")
def add_product(p: Product, db: Session = Depends(get_db)):
    new_product = database_sql.Product(**p.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

# ✅ Update
@app.put("/products/{id}")
def update_product(id: int, p: Product, db: Session = Depends(get_db)):
    product = db.query(database_sql.Product).filter(database_sql.Product.id == id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = p.name
    product.des = p.des
    product.price = p.price
    product.quantity = p.quantity

    db.commit()
    db.refresh(product)
    return product

# ✅ Delete
@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.query(database_sql.Product).filter(database_sql.Product.id == id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return {"message": "Deleted successfully"}