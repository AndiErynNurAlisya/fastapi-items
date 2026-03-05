from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Items API", version="1.0.0")


@app.on_event("startup")
def seed_data():
    from database import SessionLocal
    db = SessionLocal()
    if db.query(models.Item).count() == 0:
        sample = [
            models.Item(name="Laptop",   description="Gaming laptop",        price=15000000),
            models.Item(name="Mouse",    description="Wireless mouse",        price=250000),
            models.Item(name="Keyboard", description="Mechanical keyboard",   price=750000),
        ]
        db.add_all(sample)
        db.commit()
    db.close()


@app.get("/items/", response_model=List[schemas.ItemResponse])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Ambil semua item dari database."""
    return db.query(models.Item).offset(skip).limit(limit).all()


@app.get("/items/{item_id}", response_model=schemas.ItemResponse)
def read_item(item_id: int, db: Session = Depends(get_db)):
    """Ambil satu item berdasarkan ID."""
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item