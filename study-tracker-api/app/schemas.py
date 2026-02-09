from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum

# Enum for task status
class TaskStatus(str, Enum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"

# ============ COURSE SCHEMAS ============

class CourseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Course name")

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)

class CourseOut(CourseBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True  # Allows SQLAlchemy models to be converted

# ============ TASK SCHEMAS ============

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    status: TaskStatus = TaskStatus.TODO
    due_date: Optional[datetime] = None
    course_id: int

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    status: Optional[TaskStatus] = None
    due_date: Optional[datetime] = None

class TaskOut(TaskBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============ NOTE SCHEMAS ============

class NoteBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)
    course_id: int

class NoteCreate(NoteBase):
    pass

class NoteOut(NoteBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True