import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies import get_current_user
from models.todo_list import TodoList
from models.user import User

router = APIRouter(
    tags=["Sharing"]
)


@router.post("/lists/{list_id}/share")
def generate_share_link(
    list_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    todo_list = (
        db.query(TodoList)
        .filter(
            TodoList.id == list_id,
            TodoList.user_id == current_user.id
        )
        .first()
    )

    if not todo_list:
        raise HTTPException(
            status_code=404,
            detail="Todo List not found"
        )

    if not todo_list.share_token:
        todo_list.share_token = secrets.token_urlsafe(32)

    todo_list.is_public = True

    db.commit()
    db.refresh(todo_list)

    return {
        "share_url":
        f"http://localhost:5173/share/{todo_list.share_token}"
    }


@router.get("/share/{token}")
def get_shared_list(
    token: str,
    db: Session = Depends(get_db),
):

    todo_list = (
        db.query(TodoList)
        .filter(
            TodoList.share_token == token,
            TodoList.is_public == True
        )
        .first()
    )

    if not todo_list:
        raise HTTPException(
            status_code=404,
            detail="Shared list not found"
        )

    return {
        "id": str(todo_list.id),
        "title": todo_list.title,
        "items": [
            {
                "id": str(item.id),
                "title": item.title,
                "description": item.description,
                "completed": item.completed,
                "priority": item.priority.value,
                "due_date": item.due_date,
            }
            for item in todo_list.todo_items
        ]
    }


@router.delete("/lists/{list_id}/share")
def disable_share(
    list_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    todo_list = (
        db.query(TodoList)
        .filter(
            TodoList.id == list_id,
            TodoList.user_id == current_user.id
        )
        .first()
    )

    if not todo_list:
        raise HTTPException(
            status_code=404,
            detail="Todo List not found"
        )

    todo_list.is_public = False
    todo_list.share_token = None

    db.commit()

    return {
        "message": "Sharing disabled successfully"
    }