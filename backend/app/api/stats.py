from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies import get_current_user
from models.todo_items import Priority, TodoItem
from models.todo_list import TodoList
from models.user import User

router = APIRouter(
    prefix="/stats",
    tags=["Statistics"],
)


@router.get("")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    total_lists = (
        db.query(TodoList)
        .filter(TodoList.user_id == current_user.id)
        .count()
    )

    total_items = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(TodoList.user_id == current_user.id)
        .count()
    )

    completed_items = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoList.user_id == current_user.id,
            TodoItem.completed == True,
        )
        .count()
    )

    pending_items = total_items - completed_items

    completion_percentage = (
        (completed_items / total_items) * 100
        if total_items > 0
        else 0
    )

    priority_stats = (
        db.query(
            TodoItem.priority,
            func.count(TodoItem.id),
        )
        .join(TodoList)
        .filter(TodoList.user_id == current_user.id)
        .group_by(TodoItem.priority)
        .all()
    )

    priority_summary = {
        Priority.LOW.value: 0,
        Priority.MEDIUM.value: 0,
        Priority.HIGH.value: 0,
    }

    for priority, count in priority_stats:
        priority_summary[priority.value] = count

    return {
        "total_lists": total_lists,
        "total_items": total_items,
        "completed_items": completed_items,
        "pending_items": pending_items,
        "completion_percentage": round(
            completion_percentage,
            2,
        ),
        "priority_summary": priority_summary,
    }