from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import crud, schemas
from app.db import get_db

router = APIRouter(
    prefix="/notes",
    tags=["notes"]
)


@router.post("/", response_model=schemas.NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(note: schemas.NoteCreate, db: Session = Depends(get_db)):
    """Create a new note"""
    created_note = crud.create_note(db=db, note=note)
    if not created_note:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Course with id {note.course_id} not found"
        )
    return created_note


@router.get("/", response_model=List[schemas.NoteOut])
def get_notes(
    skip: int = 0,
    limit: int = 100,
    course_id: Optional[int] = Query(None, description="Filter by course ID"),
    db: Session = Depends(get_db)
):
    """Get all notes with optional filtering by course_id"""
    return crud.get_notes(db=db, skip=skip, limit=limit, course_id=course_id)


@router.get("/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    """Get a specific note by ID"""
    note = crud.get_note(db=db, note_id=note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note"""
    success = crud.delete_note(db=db, note_id=note_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Note with id {note_id} not found"
        )
