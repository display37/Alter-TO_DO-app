from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies import get_current_user
from models.todo_list import TodoList
from models.user import User
from schemas.todo import TodoListCreate, TodoListResponse, TodoListUpdate

router = APIRouter(
    prefix="/todo-lists",
    tags=["Todo Lists"]
)

@router.post("/", response_model=TodoListResponse, status_code=status.HTTP_201_CREATED)
def create_todo_list(todo_list: TodoListCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_todo_list = TodoList(
        title=todo_list.title,
        user_id=current_user.id,
        is_PUBLIC=todo_list.is_PUBLIC
    )
    db.add(new_todo_list)
    db.commit()
    db.refresh(new_todo_list)
    return new_todo_list

@router.get("/", response_model=list[TodoListResponse])
def get_todo_lists(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_lists = db.query(TodoList).filter(TodoList.user_id == current_user.id).all()
    return todo_lists

@router.get("/{todo_list_id}", response_model=TodoListResponse)
def get_todo_list(todo_list_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_list = db.query(TodoList).filter(TodoList.id == todo_list_id, TodoList.user_id == current_user.id).first()
    if not todo_list:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo list not found")
    return todo_list
    
@router.put("/{todo_list_id}", response_model=TodoListResponse)
def update_todo_list(todo_list_id: str, todo_list_update: TodoListUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_list = db.query(TodoList).filter(TodoList.id == todo_list_id, TodoList.user_id == current_user.id).first()
    if not todo_list:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo list not found")
    
    todo_list.title = todo_list_update.title
    todo_list.is_PUBLIC = todo_list_update.is_PUBLIC
    db.commit()
    db.refresh(todo_list)
    return todo_list

@router.delete("/{todo_list_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo_list(todo_list_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_list = db.query(TodoList).filter(TodoList.id == todo_list_id, TodoList.user_id == current_user.id).first()
    if not todo_list:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo list not found")
    
    db.delete(todo_list)
    db.commit()
    return None 