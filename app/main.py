from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from app.auth import authenticate_user, create_access_token, get_current_user, require_role
from app.routes.documents import router as documents_router
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="Secured FastAPI Service", version="1.0.0")
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static",
)
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND_DIR / "index.html")
app.include_router(documents_router)
# In-memory store for testing
ITEMS_DB: dict[int, dict] = {
    1: {"id": 1, "name": "Starter Item", "owner": "alice"}
}
NEXT_ID = 2


class ItemCreate(BaseModel):
    name: str
    description: str | None = None


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"username": current_user["username"], "role": current_user["role"]}


@app.get("/admin/stats")
def get_admin_stats(admin_user: dict = Depends(require_role("admin"))):
    return {"active_users": 42, "requested_by": admin_user["username"]}


@app.get("/items")
def list_items(current_user: dict = Depends(get_current_user)):
    return list(ITEMS_DB.values())


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate, current_user: dict = Depends(get_current_user)):
    global NEXT_ID
    new_item = {
        "id": NEXT_ID,
        "name": item.name,
        "description": item.description,
        "owner": current_user["username"],
    }
    ITEMS_DB[NEXT_ID] = new_item
    NEXT_ID += 1
    return new_item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, admin_user: dict = Depends(require_role("admin"))):
    if item_id not in ITEMS_DB:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    deleted = ITEMS_DB.pop(item_id)
    return {"deleted": deleted, "deleted_by": admin_user["username"]}