from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import httpx
import os

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    todos = []
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BACKEND_URL}/todos")
            response.raise_for_status()       # raises for 4xx/5xx responses
            todos = response.json()           # safely parse JSON
        except (httpx.RequestError, httpx.HTTPStatusError, ValueError):
            todos = []                        # fallback if network error, 404, or invalid JSON

    return templates.TemplateResponse(
        "index.html", {"request": request, "todos": todos}
    )


    



@app.post("/add", response_class=HTMLResponse)
async def add_todo(request: Request, content: str = Form(...)):
    async with httpx.AsyncClient() as client:
        await client.post(f"{BACKEND_URL}/todos", json={"content": content})
        # Fetch updated list
        response = await client.get(f"{BACKEND_URL}/todos")
        todos = response.json()

    return templates.TemplateResponse(
        "todo_list.html", {"request": request, "todos": todos}
    )


@app.post("/toggle/{todo_id}", response_class=HTMLResponse)
async def toggle_todo(request: Request, todo_id: str):
    async with httpx.AsyncClient() as client:
        await client.put(f"{BACKEND_URL}/todos/{todo_id}/toggle")
        # Fetch updated list
        response = await client.get(f"{BACKEND_URL}/todos")
        todos = response.json()
    return templates.TemplateResponse(
        "todo_list.html", {"request": request, "todos": todos}
    )


@app.delete("/delete/{todo_id}", response_class=HTMLResponse)
async def delete_todo(request: Request, todo_id: str):
    async with httpx.AsyncClient() as client:
        await client.delete(f"{BACKEND_URL}/todos/{todo_id}")
        # Fetch updated list
        response = await client.get(f"{BACKEND_URL}/todos")
        todos = response.json()
    return templates.TemplateResponse(
        "todo_list.html", {"request": request, "todos": todos}
    )
