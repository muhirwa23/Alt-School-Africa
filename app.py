import os
import shutil
from fastapi import FastAPI, HTTPException, Form, File, UploadFile
from pydantic import BaseModel
from typing import List
from datetime import datetime
from uuid import uuid4  # Generates unique IDs automatically

app = FastAPI()

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Databases - store by user_id for better lookups
student_db = {}
teacher_db = {}
assignment_db = {}

# Data models
class Student(BaseModel):
    name: str
    email: str
    user_id: str = None  # Auto-generated

class Teacher(BaseModel):
    name: str
    email: str
    user_id: str = None  # Auto-generated

class Assignment(BaseModel):
    title: str
    student_name: str
    subject: str
    description: str
    filename: str
    comments: List[str] = []

# Auto-generate UUID function
def generate_user_id() -> str:
    return str(uuid4())

## Student Endpoints
@app.post("/students/")
async def register_student(student: Student):
    # Check if student already exists by name OR email
    # student_db.values() contains the actual dicts
    if any(s['name'] == student.name or s['email'] == student.email for s in student_db.values()):
        raise HTTPException(status_code=400, detail='Student already exists')
    
    # Auto-generate unique user_id
    user_id = generate_user_id()
    student_data = student.dict()
    student_data['user_id'] = user_id
    
    # Store by user_id (primary key)
    student_db[user_id] = student_data
    return {"message": "Student registered successfully", "user_id": user_id}

@app.put("/students/{user_id}")
async def update_student(user_id: str, student: Student):
    if user_id not in student_db:
        raise HTTPException(status_code=404, detail='Student not found')
    
    # Update with new data, preserve user_id
    student_data = student.dict()
    student_data['user_id'] = user_id
    student_db[user_id] = student_data
    return {"message": "Student updated successfully"}

@app.delete("/students/{user_id}")
async def delete_student(user_id: str):
    if user_id not in student_db:
        raise HTTPException(status_code=404, detail='Student not found')
    del student_db[user_id]
    return {"message": "Student deleted successfully"}

## Teacher Endpoints
@app.post("/teachers/")
async def register_teacher(teacher: Teacher):
    if any(t['name'] == teacher.name or t['email'] == teacher.email for t in teacher_db.values()):
        raise HTTPException(status_code=400, detail="Teacher already exists")
    
    user_id = generate_user_id()
    teacher_data = teacher.dict()
    teacher_data['user_id'] = user_id
    teacher_db[user_id] = teacher_data
    return {"message": "Teacher registered successfully", "user_id": user_id}

@app.put("/teachers/{user_id}")
async def update_teacher(user_id: str, teacher: Teacher):
    if user_id not in teacher_db:
        raise HTTPException(status_code=404, detail='Teacher not found')
    
    teacher_data = teacher.dict()
    teacher_data['user_id'] = user_id
    teacher_db[user_id] = teacher_data
    return {"message": "Teacher updated successfully"}

@app.delete("/teachers/{user_id}")
async def delete_teacher(user_id: str):
    if user_id not in teacher_db:
        raise HTTPException(status_code=404, detail='Teacher not found')
    del teacher_db[user_id]
    return {"message": "Teacher deleted successfully"}  
@app.post("/assignments/")
async def create_assignment(
    student_name: str = Form(...),
    subject: str = Form(...),
    description: str = Form(...),
    file: UploadFile = File(...)
):
    # Generate ID for assignment
    assignment_id = generate_user_id()
    
    # Save file to disk
    file_path = os.path.join(UPLOAD_DIR, f"{assignment_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Store data
    assignment_data = {
        "id": assignment_id,
        "student_name": student_name,
        "subject": subject,
        "description": description,
        "filename": file.filename,
        "file_path": file_path,
        "comments": []
    }
    
    assignment_db[assignment_id] = assignment_data
    return {"message": "Assignment submitted successfully", "assignment_id": assignment_id}

@app.get("/assignments/")
async def list_assignments():
    return list(assignment_db.values())

@app.get("/students/{name}/assignments/")
async def list_assignments_by_student(name: str):
    assignments = [assign for assign in assignment_db.values() if assign['student_name'] == name]
    return assignments

@app.post("/assignments/{assignment_id}/comment")
async def add_comment(
    assignment_id: str,
    teacher_name: str = Form(...),
    comment: str = Form(...)
):
    if assignment_id not in assignment_db:
        raise HTTPException(status_code=404, detail='Assignment not found')
    
    # Format: "TeacherName: Comment"
    full_comment = f"{teacher_name}: {comment}"
    assignment_db[assignment_id]['comments'].append(full_comment)
    return {"message": "Comment added successfully", "comments": assignment_db[assignment_id]['comments']}
