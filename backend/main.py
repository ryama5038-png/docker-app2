import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/test_db")
ASYNC_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1) if DATABASE_URL.startswith("postgresql://") else DATABASE_URL
engine = create_async_engine(ASYNC_DATABASE_URL, echo=False)

# リクエストデータの型定義
class MenuCreate(BaseModel):
    name: str
    price: int

# 1. 一覧取得 (GET)
@app.get("/api/menu")
async def get_menu():
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT id, name, price FROM menu_items ORDER BY id;"))
        return [{"id": row.id, "name": row.name, "price": row.price} for row in result]

# 2. 新規登録 (POST)
@app.post("/api/menu")
async def create_menu(item: MenuCreate):
    async with engine.begin() as conn:
        result = await conn.execute(
            text("INSERT INTO menu_items (name, price) VALUES (:name, :price) RETURNING id, name, price;"),
            {"name": item.name, "price": item.price}
        )
        row = result.fetchone()
        return {"id": row.id, "name": row.name, "price": row.price}

# 3. 削除 (DELETE)
@app.delete("/api/menu/{item_id}")
async def delete_menu(item_id: int):
    async with engine.begin() as conn:
        result = await conn.execute(
            text("DELETE FROM menu_items WHERE id = :id;"),
            {"id": item_id}
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
        return {"message": "Deleted"}
