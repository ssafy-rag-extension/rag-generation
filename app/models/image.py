"""
FILE 테이블 모델
이미지 파일 메타데이터를 저장하는 모델
"""

from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, CHAR, BINARY
from sqlalchemy.dialects.mysql import BINARY as MySQL_BINARY, CHAR as MySQL_CHAR
from datetime import datetime
import uuid
from .base import Base

class File(Base):
    """
    FILE 테이블 모델
    MinIO에 저장된 이미지 파일의 메타데이터 관리
    """

    __tablename__ = "FILE"

    #Primary Key
    file_no = Column(
        "FILE_NO",
        MySQL_BINARY(16),
        primary_key=True,
        default=lambda: uuid.uuid4().bytes
    )

    # Foreign Keys
    user_no = Column(
        "USER_NO",
        MySQL_BINARY(16),
        ForeignKey("USER.USER_NO"),
        nullable=False,
        index=True
    )

    file_category_no = Column(
        "FILE_CATEGORY_NO",
        MySQL_BINARY(16),
        ForeignKey("FILE_CATEGORY.FILE_CATEGORY_NO"),
        nullable=False,
        index=True
    )
    
    offer_no = Column(
        "OFFER_NO",
        MySQL_CHAR(10),
        ForeignKey("OFFER.OFFER_NO"),
        nullable=False,
        index=True
    )
    
    collection_no = Column(
        "COLLECTION_NO",
        MySQL_BINARY(16),
        nullable=True,
        index=True
    )
    
    source_no = Column(
        "SOURCE_NO",
        MySQL_BINARY(16),
        ForeignKey("FILE.FILE_NO"),
        nullable=True,
        index=True
    )

    # File Metadata
    name = Column("NAME", String(255), nullable=False)
    size = Column("SIZE", Integer, nullable=False, comment="byte 단위")
    type = Column("TYPE", String(20), nullable=False, comment="pdf, png, xlsx")
    hash = Column("HASH", String(255), nullable=False)
    description = Column("DESCRIPTION", Text, nullable=False)
    
    # MinIO 정보
    bucket = Column("BUCKET", String(255), nullable=False, comment="minIO 버킷 이름")
    path = Column("PATH", String(255), nullable=False)
    
    # Timestamps
    created_at = Column("CREATED_AT", DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column("UPDATED_AT", DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<File(file_no={self.file_no.hex if self.file_no else None}, name={self.name}, path={self.path})>"