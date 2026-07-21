from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies import get_current_user
from models.todo_items import TodoItem
from models.todo_list import TodoList
from models.user import User
from schemas.todo import (
    TodoItemCreate,
    TodoItemUpdate,
    TodoItemResponse,
)

router = APIRouter(
    tags=["Todo Items"]
)


@router.post(
    "/lists/{list_id}/items",
    response_model=TodoItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_item(
    list_id: UUID,
    payload: TodoItemCreate,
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

    item = TodoItem(
        title=payload.title,
        description=payload.description,
        due_date=payload.due_date,
        priority=payload.priority,
        todo_list_id=todo_list.id,
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item


@router.get(
    "/lists/{list_id}/items",
    response_model=list[TodoItemResponse]
)
def get_items(
    list_id: UUID,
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

    return (
        db.query(TodoItem)
        .filter(TodoItem.todo_list_id == list_id)
        .all()
    )


@router.put(
    "/items/{item_id}",
    response_model=TodoItemResponse
)
def update_item(
    item_id: UUID,
    payload: TodoItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    item = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoItem.id == item_id,
            TodoList.user_id == current_user.id
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Todo Item not found"
        )

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return item


@router.patch(
    "/items/{item_id}/toggle",
    response_model=TodoItemResponse
)
def toggle_item(
    item_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    item = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoItem.id == item_id,
            TodoList.user_id == current_user.id
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Todo Item not found"
        )

    item.completed = not item.completed

    db.commit()
    db.refresh(item)

    return item


@router.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_item(
    item_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    item = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoItem.id == item_id,
            TodoList.user_id == current_user.id
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Todo Item not found"
        )

    db.delete(item)
    db.commit()