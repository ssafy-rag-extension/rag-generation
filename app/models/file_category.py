"""
FILE_CATEGORY 테이블 모델
"""
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.mysql import BINARY as MySQL_BINARY
from datetime import datetime
from .base import Base


class FileCategory(Base):
    """
    FILE_CATEGORY 테이블 모델
    파일 카테고리 정보를 저장
    """
    __tablename__ = "FILE_CATEGORY"
    
    # Primary Key
    file_category_no = Column(
        "FILE_CATEGORY_NO",
        MySQL_BINARY(16),
        primary_key=True
    )
    
    # Category Information
    name = Column("NAME", String(50), nullable=False, unique=True)
    
    # Timestamps
    created_at = Column("CREATED_AT", DateTime(6), nullable=False)
    updated_at = Column("UPDATED_AT", DateTime(6), nullable=False)
    
    def __repr__(self):
        return f"<FileCategory(file_category_no={self.file_category_no.hex if self.file_category_no else None}, name={self.name})>"

