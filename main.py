# Short FastAPI ToDo application
# Provides CRUD operations for a simple ToDo list stored in a local SQLite database.
# - todo_id (int, primary key)
# - content (str)
# - completed (bool, default False)

import warnings
warnings.filterwarnings("ignore")
from typing import List, Optional
import uvicorn
from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from fastapi_mcp import FastApiMCP
# --------------------------
# Database setup
# --------------------------
DATABASE_URL = "sqlite:///./todos.db"

# Create the SQLAlchemy engine (SQLite local file) and session factory
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that yields a database session and ensures it's closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------
# ORM model
# --------------------------
class Todo(Base):
    """SQLAlchemy model for a ToDo item."""

    __tablename__ = "todos"

    todo_id = Column(Integer, primary_key=True, index=True)
    content = Column(String, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)


# Create database tables
Base.metadata.create_all(bind=engine)


# --------------------------
# Pydantic schemas
# --------------------------
class TodoBase(BaseModel):
    content: str


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    content: Optional[str] = None
    completed: Optional[bool] = None


class TodoOut(TodoBase):
    todo_id: int
    completed: bool

    class Config:
        orm_mode = True


# --------------------------
# FastAPI application
# --------------------------
app = FastAPI(title="Simple ToDo API", version="1.0")


@app.get("/", summary="Welcome")
def read_root():
    """Root endpoint returning a welcome message."""
    return {"message": "Welcome to the Simple ToDo API"}


@app.get("/todos", response_model=List[TodoOut], summary="Get all todos", operation_id="get_all_todos")
def get_todos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Return a list of all todos (supports pagination via skip/limit)."""
    todos = db.query(Todo).offset(skip).limit(limit).all()
    return todos


@app.get("/todos/{todo_id}", response_model=TodoOut, summary="Get todo by ID", operation_id="get_todo")
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    """Return a single todo by `todo_id` or raise 404 if not found."""
    todo = db.query(Todo).filter(Todo.todo_id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo


@app.post("/todos", response_model=TodoOut, status_code=status.HTTP_201_CREATED, summary="Create a new todo", operation_id="create_todo")
def create_todo(payload: TodoCreate, db: Session = Depends(get_db)):
    """Create a new todo with the provided content."""
    todo = Todo(content=payload.content, completed=False)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.put("/todos/{todo_id}", response_model=TodoOut, summary="Update an existing todo", operation_id="update_todo")
def update_todo(todo_id: int, payload: TodoUpdate, db: Session = Depends(get_db)):
    """Update fields on an existing todo. Only provided fields are updated."""
    todo = db.query(Todo).filter(Todo.todo_id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    if payload.content is not None:
        todo.content = payload.content
    if payload.completed is not None:
        todo.completed = payload.completed

    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a todo", operation_id="delete_todo")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Delete a todo by ID. Returns 204 No Content on success."""
    todo = db.query(Todo).filter(Todo.todo_id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return None


#if __name__ == "__main__":

mcp = FastApiMCP(app,include_operations=["get_all_todos","create_todo","update_todo","delete_todo"])
mcp.mount()
#uvicorn.run(app, host="127.0.0.1", port=8000)
#uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
