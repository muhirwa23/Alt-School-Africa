# 🎓 Student Assignment Submission System (SASS)

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

A robust, enterprise-grade backend system designed for streamlined assignment management. This API allows students to securely submit assignments with file handling and enables teachers to review and provide structured feedback.

---

## 🏛️ System Architecture

Built with a focus on **Performance**, **Type Safety**, and **Clean Code**, the system leverages:
- **FastAPI**: For high-performance asynchronous API endpoints.
- **Pydantic**: For strict data validation and schema enforcement.
- **Local Storage Engine**: Structured file handling in the `/uploads` directory to ensure data persistence for submitted documents.

---

## 🛣️ API Documentation

### 👥 User Management
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/students/` | Register a new student with unique ID generation. |
| `POST` | `/teachers/` | Register a new instructor profile. |

### 📚 Assignment Workflow
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/assignments/` | Submit an assignment (Form-data + File Upload). |
| `GET` | `/assignments/` | Retrieve a list of all global submissions. |
| `GET` | `/students/{name}/assignments/` | Filter submissions by a specific student. |
| `POST` | `/assignments/{id}/comment` | Teacher feedback system (Form-data). |

---

## 🏗️ Technical Implementation Details

### 1. Robust File Handling
Unlike basic implementations, this system physically saves files to the disk using a collision-resistant naming convention:
`{assignment_id}_{original_filename}`. This ensures no data is lost during concurrent submissions.

### 2. Intelligent Conflict Resolution
The registration logic performs real-time validation to prevent duplicate entries based on both **Name** and **Email** criteria, maintaining data integrity across the `student_db` and `teacher_db`.

### 3. Schema-Driven Development
We use Pydantic models to ensure that every byte of data entering the system is validated against our enterprise schema before processing.

---

## 🚀 Quick Start Guide

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Launch the Engine
```bash
uvicorn app:app --reload
```

### 3. Interact
Access the Interactive API Documentation (Swagger UI) at:
👉 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🛠️ Requirements
- `fastapi`
- `uvicorn`
- `python-multipart`

---
**Developed with ❤️ for AltSchool Africa**
