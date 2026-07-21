import uuid
from sqlalchemy import Column, String, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID 
from sqlalchemy.orm import relationship

from db.database import Base

todo_item_tag= Table(
    "todo_item_tag",
    Base.metadata,
    Column("todo_item_id", UUID(as_uuid=True), ForeignKey("todo_items.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", UUID(as_uuid=True), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
)

class Tag(Base):
    __tablename__ = "tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), unique=True, nullable=False)
    color = Column(String(7), default = "#3B82F6", nullable=False)
    todo_items = relationship("TodoItem", secondary=todo_item_tag, back_populates="tags")