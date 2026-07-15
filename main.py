from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import crud
import schemas

app = FastAPI(
    title="Course Enrollment API"
)

# Tạo bảng
Base.metadata.create_all(bind=engine)


# Đăng ký khóa học
@app.post("/enrollments", status_code=status.HTTP_201_CREATED)
def create_enrollment(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(get_db)
):
    return crud.create_enrollment(db, enrollment)


# Xem các khóa học của sinh viên
@app.get("/students/{student_id}/courses")
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_student_courses(db, student_id)