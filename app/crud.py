from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
from app import models, schemas


# ============ COURSE CRUD ============

def create_course(db: Session, course: schemas.CourseCreate) -> models.Course:
    """Create a new course"""
    db_course = models.Course(name=course.name)
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course


def get_course(db: Session, course_id: int) -> Optional[models.Course]:
    """Get a single course by ID"""
    return db.query(models.Course).filter(models.Course.id == course_id).first()


def get_courses(db: Session, skip: int = 0, limit: int = 100) -> List[models.Course]:
    """Get all courses with pagination"""
    return db.query(models.Course).offset(skip).limit(limit).all()


def update_course(db: Session, course_id: int, course: schemas.CourseUpdate) -> Optional[models.Course]:
    """Update a course"""
    db_course = get_course(db, course_id)
    if not db_course:
        return None

    if course.name is not None:
        db_course.name = course.name

    db.commit()
    db.refresh(db_course)
    return db_course


def delete_course(db: Session, course_id: int) -> bool:
    """Delete a course"""
    db_course = get_course(db, course_id)
    if not db_course:
        return False

    db.delete(db_course)
    db.commit()
    return True


# ============ TASK CRUD ============

def create_task(db: Session, task: schemas.TaskCreate) -> Optional[models.Task]:
    """Create a new task"""
    # Check if course exists
    course = get_course(db, task.course_id)
    if not course:
        return None

    db_task = models.Task(
        title=task.title,
        status=task.status.value,
        due_date=task.due_date,
        course_id=task.course_id
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task(db: Session, task_id: int) -> Optional[models.Task]:
    """Get a single task by ID"""
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def get_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    course_id: Optional[int] = None,
    status: Optional[str] = None
) -> List[models.Task]:
    """Get all tasks with optional filtering by course_id and status"""
    query = db.query(models.Task)

    if course_id is not None:
        query = query.filter(models.Task.course_id == course_id)

    if status is not None:
        query = query.filter(models.Task.status == status)

    return query.offset(skip).limit(limit).all()


def update_task(db: Session, task_id: int, task: schemas.TaskUpdate) -> Optional[models.Task]:
    """Update a task"""
    db_task = get_task(db, task_id)
    if not db_task:
        return None

    if task.title is not None:
        db_task.title = task.title

    if task.status is not None:
        db_task.status = task.status.value

    if task.due_date is not None:
        db_task.due_date = task.due_date

    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int) -> bool:
    """Delete a task"""
    db_task = get_task(db, task_id)
    if not db_task:
        return False

    db.delete(db_task)
    db.commit()
    return True


# ============ NOTE CRUD ============

def create_note(db: Session, note: schemas.NoteCreate) -> Optional[models.Note]:
    """Create a new note"""
    # Check if course exists
    course = get_course(db, note.course_id)
    if not course:
        return None

    db_note = models.Note(
        content=note.content,
        course_id=note.course_id
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note


def get_note(db: Session, note_id: int) -> Optional[models.Note]:
    """Get a single note by ID"""
    return db.query(models.Note).filter(models.Note.id == note_id).first()


def get_notes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    course_id: Optional[int] = None
) -> List[models.Note]:
    """Get all notes with optional filtering by course_id"""
    query = db.query(models.Note)

    if course_id is not None:
        query = query.filter(models.Note.course_id == course_id)

    return query.offset(skip).limit(limit).all()


def delete_note(db: Session, note_id: int) -> bool:
    """Delete a note"""
    db_note = get_note(db, note_id)
    if not db_note:
        return False

    db.delete(db_note)
    db.commit()
    return True
