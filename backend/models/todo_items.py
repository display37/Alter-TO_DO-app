import uuid
import enum

from sqlalchemy import Boolean, Column, Date,DateTime, String, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func 

from db.database import Base

class Priority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class TodoItem(Base):
    __tablename__ = "todo_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(Date, nullable=True)
    priority = Column(Enum(Priority), default=Priority.MEDIUM, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    todo_list_id = Column(UUID(as_uuid=True), ForeignKey("todo_lists.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    todo_list = relationship("TodoList", back_populates="todo_items")
    