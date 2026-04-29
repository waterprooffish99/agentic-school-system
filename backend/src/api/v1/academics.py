from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.api.middleware.rbac import PRINCIPAL_OR_ABOVE
from src.core.auth import TokenPayload, get_current_user
from src.database.session import get_db
from src.models import ClassSection as ClassSectionModel, User as UserModel
from src.api.v1.schemas import ClassSectionTeacherRead


router = APIRouter(prefix="/v1/academics", tags=["Academics"])


@router.get(
    "/classes",
    response_model=List[ClassSectionTeacherRead],
    dependencies=[Depends(PRINCIPAL_OR_ABOVE)],
    summary="List all classes and sections with assigned teacher details",
)
async def list_classes(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user),
):
    stmt = (
        select(ClassSectionModel)
        .where(ClassSectionModel.tenant_id == current_user.tenant_id)
        .options(joinedload(ClassSectionModel.teacher)) # Eager load teacher relationship
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    class_sections = result.scalars().all()

    response_list = []
    for cs in class_sections:
        teacher_full_name = cs.teacher.full_name if cs.teacher else None
        response_list.append(
            ClassSectionTeacherRead(
                id=cs.id,
                tenant_id=cs.tenant_id,
                class_name=cs.class_name,
                section=cs.section,
                teacher_id=cs.teacher_id,
                academic_year=cs.academic_year,
                description=cs.description,
                created_at=cs.created_at,
                updated_at=cs.updated_at,
                teacher_full_name=teacher_full_name,
            )
        )
    return response_list
