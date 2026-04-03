from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import database as db

app = FastAPI(title="CMS Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For dev purposes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    db.init_db()

# --- Schemas ---
class LoginRequest(BaseModel):
    username: str
    password: str
    role: str

class CourseReq(BaseModel):
    code: str
    name: str
    description: Optional[str] = ""
    credits: Optional[int] = 3

class StudentReq(BaseModel):
    roll_no: str
    name: str
    email: Optional[str] = ""
    phone: Optional[str] = ""
    password: Optional[str] = ""

# --- Routes ---
@app.post("/api/auth/login")
def login(req: LoginRequest):
    print(f"Login attempt: {req.username} as {req.role}")
    if req.role == "admin":
        success = db.authenticate_admin(req.username, req.password)
        print(f"Admin auth result: {success}")
        if success:
            db.log_action(req.username, "LOGIN", "Admin logged via Web")
            return {"success": True, "user": {"name": req.username, "role": "admin"}}
    elif req.role == "student":
        ok, user = db.authenticate_student(req.username, req.password)
        if ok:
            db.log_action(user["name"], "LOGIN", "Student logged via Web")
            user["role"] = "student"
            return {"success": True, "user": user}
    
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/api/dashboard/stats")
def get_stats():
    return db.get_dashboard_stats()

@app.get("/api/dashboard/distribution")
def get_distribution():
    return db.get_enrollment_distribution()

@app.get("/api/courses")
def list_courses():
    return db.get_courses()

@app.get("/api/students")
def list_students():
    return db.get_students()
class AttendanceRecord(BaseModel):
    student_id: int
    status: str

class AttendanceBatch(BaseModel):
    course_id: int
    date: str
    records: List[AttendanceRecord]

# --- Routes ---
@app.get("/api/courses/{id}/students")
def get_course_students(id: int):
    return db.get_enrolled_students(id)

@app.get("/api/attendance")
def get_attendance_records(course_id: int, date: str):
    return db.get_attendance(course_id, date)

@app.post("/api/attendance")
def post_attendance(req: AttendanceBatch):
    db.save_attendance_batch(req.course_id, req.date, [r.dict() for r in req.records])
    return {"success": True}
