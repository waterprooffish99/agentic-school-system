from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from src.api.middleware.rbac import PRINCIPAL_OR_ABOVE
from src.core.auth import TokenPayload, get_current_user
from src.database.session import get_db
from src.models import Student as StudentModel, User as UserModel
from src.api.v1.schemas import StudentDetailRead, AcademicRecord, MedicalInfo, DisciplinaryInfo


router = APIRouter(prefix="/v1/students", tags=["Students"])

# ── Pydantic Schemas (local to students API for list view) ──────────────────────────────────

class StudentListItem(BaseModel):
    id: UUID
    student_id: str = Field(..., description="School-specific identifier")
    full_name: str
    class_name: str
    section: str
    gpa: Optional[float] = None

    @classmethod
    def from_orm(cls, student: StudentModel):
        gpa = student.academic_record.get("gpa") if student.academic_record else None
        return cls(
            id=student.id,
            student_id=student.student_id,
            full_name=student.full_name,
            class_name=student.class_name,
            section=student.section,
            gpa=gpa
        )

# ── Endpoints ─────────────────────────────────────────────────────────

@router.get(
    "",
    response_model=List[StudentListItem],
    dependencies=[Depends(PRINCIPAL_OR_ABOVE)],
    summary="List all students with optional search and pagination",
)
async def list_students(
    search_query: Optional[str] = Query(None, description="Search by student full name or student ID"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    query = select(StudentModel).where(StudentModel.tenant_id == current_user.tenant_id)

    if search_query:
        query = query.where(
            or_(
                StudentModel.full_name.ilike(f"%{search_query}%"),
                StudentModel.student_id.ilike(f"%{search_query}%"),
            )
        )

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    students = result.scalars().all()

    return [StudentListItem.from_orm(s) for s in students]

@router.get(
    "/{student_id}",
    response_model=StudentDetailRead, # Use the imported schema
    dependencies=[Depends(PRINCIPAL_OR_ABOVE)],
    summary="Retrieve a student's detailed profile",
)
async def get_student_profile(
    student_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    stmt = (
        select(StudentModel, UserModel.full_name)
        .outerjoin(UserModel, StudentModel.parent_user_id == UserModel.id)
        .where(
            and_(
                StudentModel.id == student_id,
                StudentModel.tenant_id == current_user.tenant_id,
            )
        )
    )
    result = await db.execute(stmt)
    student_data = result.first()

    if not student_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    student, parent_name = student_data
    # Serialize relationship objects safely to avoid TypeError when unpacking
    academic_record = AcademicRecord(**(dict(student.academic_record) if student.academic_record else {}))
    medical_info = MedicalInfo(**(dict(student.medical_info) if student.medical_info else {}))
    disciplinary_info = DisciplinaryInfo(**(dict(student.disciplinary_info) if student.disciplinary_info else {}))
    return StudentDetailRead(
        id=student.id,
        student_id=student.student_id,
        full_name=student.full_name,
        class_name=student.class_name,
        section=student.section,
        parent_name=parent_name,
        academic_record=academic_record,
        medical_info=medical_info,
        disciplinary_info=disciplinary_info,
        created_at=student.created_at,
        updated_at=student.updated_at,
    )