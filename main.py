from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis
import uuid
from typing import List, Optional
import json

app = FastAPI()

# Connect to Redis
# Host 'redis' matches the service name in docker-compose
r = redis.Redis(host="todo-app", port=6379, decode_responses=True)


class TodoItem(BaseModel):
    id: Optional[str] = None
    content: str
    completed: bool = False


@app.get("/")
def read_root():
    return {"message": "Welcome to the Redis TODO App. Go to /docs for the API UI."}


@app.get("/todos", response_model=List[TodoItem])
def get_todos():
    todos = []
    for key in r.scan_iter("todo:*"):
        data = r.hgetall(key)
        if not data:
            continue

        todos.append(
            TodoItem(
                id=data.get("id"),
                content=data.get("content"),
                completed=data.get("completed") == "True",
            )
        )
    return todos



@app.post("/todos", response_model=TodoItem)
def create_todo(todo: TodoItem):
    todo_id = str(uuid.uuid4())
    todo.id = todo_id

    # Store as a hash in Redis
    key = f"todo:{todo_id}"
    r.hset(
        key,
        mapping={
            "id": todo.id,
            "content": todo.content,
            "completed": str(todo.completed),
        },
    )
    return todo


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: str):
    key = f"todo:{todo_id}"
    if not r.exists(key):
        raise HTTPException(status_code=404, detail="Todo not found")
    r.delete(key)
    return {"message": "Todo deleted"}


@app.put("/todos/{todo_id}/toggle", response_model=TodoItem)
def toggle_todo(todo_id: str):
    key = f"todo:{todo_id}"
    if not r.exists(key):
        raise HTTPException(status_code=404, detail="Todo not found")

    # Get current status
    current_status = r.hget(key, "completed") == "True"
    new_status = not current_status

    r.hset(key, "completed", str(new_status))

    # Fetch updated item
    data = r.hgetall(key)
    return TodoItem(
        id=data.get("id"),
        content=data.get("content"),
        completed=data.get("completed") == "True",
    )
