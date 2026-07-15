from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from models import Student, Course, Enrollment
from schemas import EnrollmentCreate

# Đăng ký khóa học
def create_enrollment(db: Session, enrollment: EnrollmentCreate):

    # Kiểm tra sinh viên
    student = db.query(Student).filter(
        Student.id == enrollment.student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Kiểm tra khóa học
    course = db.query(Course).filter(
        Course.id == enrollment.course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # Kiểm tra trạng thái sinh viên
    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Student is inactive"
        )

    # Kiểm tra trạng thái khóa học
    if course.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Course is closed"
        )

    # Kiểm tra đăng ký trùng
    check = db.query(Enrollment).filter(
        Enrollment.student_id == enrollment.student_id,
        Enrollment.course_id == enrollment.course_id
    ).first()

    if check:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled"
        )

    # Kiểm tra số lượng sinh viên
    total = db.query(Enrollment).filter(
        Enrollment.course_id == enrollment.course_id
    ).count()

    if total >= course.max_students:
        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )

    # Tạo đăng ký
    new_enrollment = Enrollment(
        student_id=enrollment.student_id,
        course_id=enrollment.course_id,
        enrolled_at=datetime.now()
    )

    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)

    return new_enrollment


# Danh sách khóa học của sinh viên
def get_student_courses(db: Session, student_id: int):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    enrollments = db.query(Enrollment).filter(
        Enrollment.student_id == student_id
    ).all()

    courses = []

    for enrollment in enrollments:
        course = db.query(Course).filter(
            Course.id == enrollment.course_id
        ).first()

        if course:
            courses.append({
                "id": course.id,
                "name": course.name
            })

    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses
    }
