from sqlalchemy import Column, Integer, Float, String, DateTime, JSON
from datetime import datetime
from app.db.database import Base


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    gre_score = Column(Float)
    toefl_score = Column(Float)
    university_rating = Column(Integer)
    sop = Column(Float)
    lor = Column(Float)
    cgpa = Column(Float)
    research = Column(Integer)
    study_time = Column(Float)
    absences = Column(Integer)
    failures = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer)
    model_name = Column(String)
    prediction_type = Column(String)
    result = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)