from datetime import date, datetime
from uuid import UUID
from typing import List, Optional
from pydantic import BaseModel, EmailStr, ConfigDict, Field


from models.todo_items import Priority
class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50, examples=["Work", "Personal", "Urgent"]) 
    color: Optional[str] = Field(default=None, examples=["#FF5733", "#33FF57", "#3357FF"])  # Optional color field

class TagResponse(BaseModel):
    id: UUID
    name: str
    color: Optional[str] = None  # Optional color field
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TodoItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255, examples=["Buy groceries", "Finish project report"])
    description: Optional[str] = Field(default=None, examples=["Remember to buy milk and eggs", "Complete the final draft of the report"])
    due_date: Optional[date] = Field(default=None, examples=["2023-12-31"])
    priority: Priority = Field(default=Priority.MEDIUM, examples=[Priority.LOW, Priority.MEDIUM, Priority.HIGH])
    is_completed: bool = Field(default=False, examples=[True, False])
    todo_list_id: UUID

class TodoItemUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255, examples=["Buy groceries", "Finish project report"])
    description: Optional[str] = Field(default=None, examples=["Remember to buy milk and eggs", "Complete the final draft of the report"])
    due_date: Optional[date] = Field(default=None, examples=["2023-12-31"])
    priority: Optional[Priority] = Field(default=None, examples=[Priority.LOW, Priority.MEDIUM, Priority.HIGH])
    is_completed: Optional[bool] = Field(default=None, examples=[True, False])  

class TodoItemResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    priority: Priority
    is_completed: bool
    todo_list_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TodoListCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100, examples=["My Todo List", "Work Tasks"])
    user_id: UUID
    is_PUBLIC: bool = Field(default=False, examples=[True, False])

class TodoListUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100, examples=["My Todo List", "Work Tasks"])
    is_PUBLIC: Optional[bool] = Field(default=None, examples=[True, False])

class TodoListResponse(BaseModel):
    id: UUID
    title: str
    user_id: UUID
    is_PUBLIC: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    todo_items: List[TodoItemResponse] = []

    model_config = ConfigDict(from_attributes=True)