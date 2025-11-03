"""
FILE 테이블 조회 Repository
"""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models import File


class FileRepository:
    @staticmethod
    async def find_by_file_no(
        db: AsyncSession,
        file_no: bytes
    ) -> Optional[File]:
        result = await db.execute(
            select(File).where(File.file_no == file_no)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def save(
        db: AsyncSession,
        file_record: File
    ) -> File:
        db.add(file_record)
        await db.commit()
        await db.refresh(file_record)
        return file_record

