from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import assert_can_view, get_current_user, is_staff
from app.db.database import get_db
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentResponse

router = APIRouter()


@router.post("", response_model=StudentResponse, status_code=201)
def create_student(student: StudentCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = student.model_dump()
    data["user_id"] = user.id
    db_student = Student(**data)
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@router.get("", response_model=list[StudentResponse])
def list_students(db: Session = Depends(get_db), user=Depends(get_current_user)):
    query = db.query(Student)
    if not is_staff(user):
        query = query.filter(Student.user_id == user.id)
    return query.order_by(Student.created_at.desc()).limit(300).all()


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    assert_can_view(user, student.user_id)
    return student
