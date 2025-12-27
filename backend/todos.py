from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from database import get_connection
from auth import get_current_user

router = APIRouter()

class TodoCreate(BaseModel):
    title: str
    date: str

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    is_completed: Optional[int] = None

@router.post("/todos")
def add_todo(todo: TodoCreate, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO todos (todo_id, title, todo_date, is_completed, user_id)
        VALUES (app_todo_seq.NEXTVAL, :t, TO_DATE(:d,'YYYY-MM-DD'), 0, :u)
        """,
        {"t": todo.title, "d": todo.date, "u": user_id}
    )

    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Todo added"}

@router.get("/todos")
def get_todos(todo_date: str, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT todo_id, title, is_completed
        FROM todos
        WHERE user_id=:u AND TRUNC(todo_date)=TO_DATE(:d,'YYYY-MM-DD')
        ORDER BY todo_id
        """,
        {"u": user_id, "d": todo_date}
    )

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [{"todo_id": r[0], "title": r[1], "is_completed": r[2]} for r in rows]

@router.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()

    if todo.title is not None:
        cur.execute(
            "UPDATE todos SET title=:t WHERE todo_id=:i AND user_id=:u",
            {"t": todo.title, "i": todo_id, "u": user_id}
        )

    if todo.is_completed is not None:
        cur.execute(
            "UPDATE todos SET is_completed=:c WHERE todo_id=:i AND user_id=:u",
            {"c": todo.is_completed, "i": todo_id, "u": user_id}
        )

    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Updated"}

@router.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, user_id: int = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM todos WHERE todo_id=:i AND user_id=:u",
        {"i": todo_id, "u": user_id}
    )

    conn.commit()
    cur.close()
    conn.close()
    return {"message": "Deleted"}
