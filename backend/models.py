from pydantic import BaseModel, Field
from typing import Optional, List


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    status: str = Field("todo", pattern="^(todo|doing|done)$")
    priority: str = Field("medium", pattern="^(high|medium|low)$")
    category: str = ""
    tags: List[str] = []
    due_date: str = ""


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(todo|doing|done)$")
    priority: Optional[str] = Field(None, pattern="^(high|medium|low)$")
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    due_date: Optional[str] = None
    sort_order: Optional[int] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    category: str
    tags: List[str]
    due_date: str
    sort_order: int
    created_at: str
    updated_at: str
    completed_at: Optional[str] = None