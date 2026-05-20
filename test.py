from fastapi import FastAPI
from pydantic import BaseModel

#Create instance of FastAPI
app = FastAPI()

fake_db = []

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True # Default value

# Route
# Async - can run without blocking other tasks.
@app.get("/")
async def root():
    return {"message": "Hello World"}

# Add another route
@app.get("/weather")
async def get_weather():
    # Here we can get weather from a database or API ...
    return {
        'location':'Berlin',
        'temperature_celcius':24,
        'condition':'sunny',
        'forecast':'clear skies all day'
    }

# Post route - we want client (frontend, mobile app, api) to send data to us
@app.post("/items")
async def create_item(item: Item):
    fake_db.append(item.dict()) # Convert the item to dictionary
    return {"message": "Item added successfully", "item":item}

@app.get("/items")
async def read_items():
    return {"items": fake_db}

# TO view docs + test: http://127.0.0.1:8000/docs
# uvicorn main:app --reload