#uvicorn main:app --reload  для запуска
import uvicorn
from pydantic import BaseModel
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Annotated
from services.redis_stats import r, init_visits, get_visits, increment_visit
from pyexpat.errors import messages

app = FastAPI()

# Define Item model
class Item(BaseModel):
    name: str
    price: float

class User(BaseModel):
    name: str
    items: dict[int, Item]

class Admin(User):
    password: str

# Temporary in-memory storage
items = {}
user = User(name="Base", items=items)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")



@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    connected = r.ping()
    if connected:
        increment_visit()
        print("Connected")
        count_visits = get_visits()
    else:
        print("Disconnected")
        count_visits = "Пока эта функция не доступна"
    message = user.items
    return templates.TemplateResponse(request, "index.html",{"message": message, "redis_status": connected, "visit_count": count_visits})



@app.post("/upload/")
async def upload_files(files: Annotated[List[UploadFile], File(description="Upload multiple files")]):
    results = []
    for file in files:
        content = await file.read()
        with open(file.filename, "wb") as f:
            f.write(content)
        results.append({"filename": file.filename, "size": len(content)})
    return {"message": "Files uploaded successfully", "files": results}


# CREATE
@app.post("/items/")
async def create_item(item: Item):
    item_id = len(items) + 1
    items[item_id] = item
    user.items[item_id] = item
    return {"id": item_id, "item": item}

# READ
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return templates.TemplateResponse("items.html", {"messages": items})

# UPDATE
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id in items:
        items[item_id] = item
        return {"message": "Item updated", "item": item}
    return {"error": "Item not found"}

# DELETE
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id in items:
        deleted_item = items.pop(item_id)
        return {"message": "Item deleted", "item": deleted_item}
    return {"error": "Item not found"}

@app.on_event("startup")
def startup_event():
    init_visits()


if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=11000)
