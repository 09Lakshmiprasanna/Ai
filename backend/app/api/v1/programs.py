from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, require_staff
from app.db.database import get_db
from app.models.program import Program
from app.schemas.program import ProgramCreate, ProgramResponse, ProgramUpdate
from app.services import audit

router = APIRouter()


@router.get("", response_model=list[ProgramResponse])
def list_programs(
    active_only: bool = True,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    query = db.query(Program)
    if active_only:
        query = query.filter(Program.is_active.is_(True))
    return query.order_by(Program.department, Program.code).all()


@router.get("/{program_id}", response_model=ProgramResponse)
def get_program(program_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    program = db.query(Program).filter(Program.id == program_id).first()
    if not program:
        raise HTTPException(status_code=404, detail="Programme not found")
    return program


@router.post("", response_model=ProgramResponse, status_code=201)
def create_program(
    payload: ProgramCreate,
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(require_staff),
):
    if db.query(Program).filter(Program.code == payload.code).first():
        raise HTTPException(status_code=409, detail="Programme code already exists")
    program = Program(**payload.model_dump())
    db.add(program)
    audit.log(db, "program.create", "program", payload.code, actor=user, request=request)
    db.commit()
    db.refresh(program)
    return program


@router.put("/{program_id}", response_model=ProgramResponse)
def update_program(
    program_id: int,
    payload: ProgramUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(require_staff),
):
    program = db.query(Program).filter(Program.id == program_id).first()
    if not program:
        raise HTTPException(status_code=404, detail="Programme not found")
    data = payload.model_dump(exclude_none=True)
    for key, value in data.items():
        setattr(program, key, value)
    audit.log(db, "program.update", "program", program.code, {"fields": sorted(data)}, actor=user, request=request)
    db.commit()
    db.refresh(program)
    return program
