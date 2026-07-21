from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies import get_current_user
from models.tag import Tag
from models.todo_items import TodoItem
from models.todo_list import TodoList
from models.user import User
from schemas.todo import TagCreate, TagResponse

router = APIRouter(
    prefix="/tags",
    tags=["Tags"],
)


@router.post(
    "",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_tag(
    payload: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    existing = (
        db.query(Tag)
        .filter(Tag.name == payload.name)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Tag already exists",
        )

    tag = Tag(
        name=payload.name,
        color=payload.color,
    )

    db.add(tag)
    db.commit()
    db.refresh(tag)

    return tag


@router.get(
    "",
    response_model=list[TagResponse],
)
def get_tags(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return db.query(Tag).all()


@router.post(
    "/{tag_id}/items/{item_id}",
    response_model=TagResponse,
)
def assign_tag(
    tag_id: UUID,
    item_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    tag = db.query(Tag).filter(Tag.id == tag_id).first()

    if not tag:
        raise HTTPException(
            status_code=404,
            detail="Tag not found",
        )

    item = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoItem.id == item_id,
            TodoList.user_id == current_user.id,
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Todo Item not found",
        )

    if tag not in item.tags:
        item.tags.append(tag)

    db.commit()
    db.refresh(tag)

    return tag


@router.delete(
    "/{tag_id}/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_tag(
    tag_id: UUID,
    item_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    tag = db.query(Tag).filter(Tag.id == tag_id).first()

    item = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoItem.id == item_id,
            TodoList.user_id == current_user.id,
        )
        .first()
    )

    if not tag or not item:
        raise HTTPException(
            status_code=404,
            detail="Resource not found",
        )

    if tag in item.tags:
        item.tags.remove(tag)

    db.commit()


@router.get(
    "/{tag_id}/items",
)
def get_items_by_tag(
    tag_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    tag = db.query(Tag).filter(Tag.id == tag_id).first()

    if not tag:
        raise HTTPException(
            status_code=404,
            detail="Tag not found",
        )

    items = (
        db.query(TodoItem)
        .join(TodoList)
        .filter(
            TodoList.user_id == current_user.id,
            TodoItem.tags.any(Tag.id == tag_id),
        )
        .all()
    )

    return items