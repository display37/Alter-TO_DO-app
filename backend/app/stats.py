from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from db.database import get_db
from models.todo_list import TodoList
from dependencies import get_current_user
from models.user import User
from  models.todo_items import TodoItem, Priority

router = APIRouter(
    prefix="/share",
    tags=["Share"]
)

@router.get("/stats", status_code=status.HTTP_200_OK)
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_todo_lists = db.query(func.count(TodoList.id)).filter(TodoList.user_id == current_user.id).scalar()
    total_todo_items = db.query(func.count(TodoItem.id)).join(TodoList).filter(TodoList.user_id == current_user.id).scalar()
    completed_todo_items = db.query(func.count(TodoItem.id)).join(TodoList).filter(TodoList.user_id == current_user.id, TodoItem.is_completed == True).scalar()
    pending_todo_items = db.query(func.count(TodoItem.id)).join(TodoList).filter(TodoList.user_id == current_user.id, TodoItem.is_completed == False).scalar()

    priority_counts = db.query(Priority, func.count(TodoItem.id)).join(TodoItem).join(TodoList).filter(TodoList.user_id == current_user.id).group_by(Priority).all()
    priority_distribution = {priority.name: count for priority, count in priority_counts}

    return {
        "total_todo_lists": total_todo_lists,
        "total_todo_items": total_todo_items,
        "completed_todo_items": completed_todo_items,
        "pending_todo_items": pending_todo_items,
        "priority_distribution": priority_distribution
    }


