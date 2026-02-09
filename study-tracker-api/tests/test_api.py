import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db import Base, get_db
from datetime import datetime

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop them after"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ============ HEALTH CHECK TESTS ============

def test_health_check():
    """Test health check endpoint returns ok"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


# ============ COURSE TESTS ============

def test_create_course():
    """Test creating a new course"""
    response = client.post("/courses/", json={"name": "Computer Science 101"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Computer Science 101"
    assert "id" in data
    assert "created_at" in data


def test_get_courses():
    """Test getting all courses"""
    # Create some courses
    client.post("/courses/", json={"name": "Math 101"})
    client.post("/courses/", json={"name": "Physics 101"})

    response = client.get("/courses/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] == "Math 101"
    assert data[1]["name"] == "Physics 101"


def test_get_course_by_id():
    """Test getting a specific course by ID"""
    create_response = client.post("/courses/", json={"name": "Chemistry 101"})
    course_id = create_response.json()["id"]

    response = client.get(f"/courses/{course_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Chemistry 101"
    assert data["id"] == course_id


def test_get_course_not_found():
    """Test getting a non-existent course returns 404"""
    response = client.get("/courses/9999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_course():
    """Test updating a course"""
    create_response = client.post("/courses/", json={"name": "Biology 101"})
    course_id = create_response.json()["id"]

    response = client.put(f"/courses/{course_id}", json={"name": "Advanced Biology"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Advanced Biology"
    assert data["id"] == course_id


def test_delete_course():
    """Test deleting a course"""
    create_response = client.post("/courses/", json={"name": "History 101"})
    course_id = create_response.json()["id"]

    response = client.delete(f"/courses/{course_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/courses/{course_id}")
    assert get_response.status_code == 404


# ============ TASK TESTS ============

def test_create_task():
    """Test creating a new task"""
    # First create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create a task
    task_data = {
        "title": "Complete homework assignment",
        "status": "todo",
        "due_date": "2026-02-01T23:59:59",
        "course_id": course_id
    }
    response = client.post("/tasks/", json=task_data)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Complete homework assignment"
    assert data["status"] == "todo"
    assert data["course_id"] == course_id


def test_create_task_invalid_course():
    """Test creating a task with invalid course_id returns 400"""
    task_data = {
        "title": "Invalid task",
        "status": "todo",
        "course_id": 9999
    }
    response = client.post("/tasks/", json=task_data)
    assert response.status_code == 400
    assert "not found" in response.json()["detail"].lower()


def test_get_tasks():
    """Test getting all tasks"""
    # Create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create tasks
    client.post("/tasks/", json={"title": "Task 1", "status": "todo", "course_id": course_id})
    client.post("/tasks/", json={"title": "Task 2", "status": "doing", "course_id": course_id})

    response = client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_filter_tasks_by_status():
    """Test filtering tasks by status"""
    # Create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create tasks with different statuses
    client.post("/tasks/", json={"title": "Task 1", "status": "todo", "course_id": course_id})
    client.post("/tasks/", json={"title": "Task 2", "status": "doing", "course_id": course_id})
    client.post("/tasks/", json={"title": "Task 3", "status": "done", "course_id": course_id})

    response = client.get("/tasks/?status=todo")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "todo"


def test_filter_tasks_by_course():
    """Test filtering tasks by course_id"""
    # Create two courses
    course1 = client.post("/courses/", json={"name": "Math 101"}).json()
    course2 = client.post("/courses/", json={"name": "Physics 101"}).json()

    # Create tasks for each course
    client.post("/tasks/", json={"title": "Math Task", "status": "todo", "course_id": course1["id"]})
    client.post("/tasks/", json={"title": "Physics Task", "status": "todo", "course_id": course2["id"]})

    response = client.get(f"/tasks/?course_id={course1['id']}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["course_id"] == course1["id"]


def test_update_task():
    """Test updating a task"""
    # Create course and task
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]
    task_response = client.post("/tasks/", json={"title": "Original Task", "status": "todo", "course_id": course_id})
    task_id = task_response.json()["id"]

    # Update task
    response = client.put(f"/tasks/{task_id}", json={"title": "Updated Task", "status": "done"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["status"] == "done"


def test_delete_task():
    """Test deleting a task"""
    # Create course and task
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]
    task_response = client.post("/tasks/", json={"title": "Task to delete", "status": "todo", "course_id": course_id})
    task_id = task_response.json()["id"]

    # Delete task
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


# ============ NOTE TESTS ============

def test_create_note():
    """Test creating a new note"""
    # Create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create a note
    note_data = {
        "content": "Remember to review chapter 5",
        "course_id": course_id
    }
    response = client.post("/notes/", json=note_data)
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Remember to review chapter 5"
    assert data["course_id"] == course_id


def test_create_note_invalid_course():
    """Test creating a note with invalid course_id returns 400"""
    note_data = {
        "content": "Invalid note",
        "course_id": 9999
    }
    response = client.post("/notes/", json=note_data)
    assert response.status_code == 400
    assert "not found" in response.json()["detail"].lower()


def test_get_notes():
    """Test getting all notes"""
    # Create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create notes
    client.post("/notes/", json={"content": "Note 1", "course_id": course_id})
    client.post("/notes/", json={"content": "Note 2", "course_id": course_id})

    response = client.get("/notes/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_filter_notes_by_course():
    """Test filtering notes by course_id"""
    # Create two courses
    course1 = client.post("/courses/", json={"name": "Math 101"}).json()
    course2 = client.post("/courses/", json={"name": "Physics 101"}).json()

    # Create notes for each course
    client.post("/notes/", json={"content": "Math Note", "course_id": course1["id"]})
    client.post("/notes/", json={"content": "Physics Note", "course_id": course2["id"]})

    response = client.get(f"/notes/?course_id={course1['id']}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["course_id"] == course1["id"]


def test_delete_note():
    """Test deleting a note"""
    # Create course and note
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]
    note_response = client.post("/notes/", json={"content": "Note to delete", "course_id": course_id})
    note_id = note_response.json()["id"]

    # Delete note
    response = client.delete(f"/notes/{note_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/notes/{note_id}")
    assert get_response.status_code == 404


def test_cascade_delete():
    """Test that deleting a course also deletes associated tasks and notes"""
    # Create a course
    course_response = client.post("/courses/", json={"name": "Math 101"})
    course_id = course_response.json()["id"]

    # Create a task and a note for the course
    task_response = client.post("/tasks/", json={"title": "Task", "status": "todo", "course_id": course_id})
    note_response = client.post("/notes/", json={"content": "Note", "course_id": course_id})
    task_id = task_response.json()["id"]
    note_id = note_response.json()["id"]

    # Delete the course
    client.delete(f"/courses/{course_id}")

    # Verify that task and note are also deleted
    task_get = client.get(f"/tasks/{task_id}")
    note_get = client.get(f"/notes/{note_id}")
    assert task_get.status_code == 404
    assert note_get.status_code == 404
