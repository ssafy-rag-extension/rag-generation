"""
이미지 정보 응답 DTO
"""
from pydantic import BaseModel, Field
from datetime import datetime


class ImageResponse(BaseModel):
    """
    이미지 정보 응답 스키마
    단일 이미지 정보를 반환
    """
    image_id: str = Field(
        ...,
        description="이미지 ID (FILE_NO)",
        example="a1b2c3d4e5f6789012345678901234"
    )
    
    url: str = Field(
        ...,
        description="MinIO에서 제공하는 이미지 URL",
        example="http://localhost:9000/image/s407/1q2w3e4r/generated/abc123.png"
    )
    
    name: str = Field(
        ...,
        description="이미지 파일명",
        example="generated_banana_20250103_123456.png"
    )
    
    size: int = Field(
        ...,
        description="파일 크기 (byte)",
        example=102400
    )
    
    type: str = Field(
        ...,
        description="파일 타입",
        example="png"
    )
    
    created_at: datetime = Field(
        ...,
        description="생성 시간",
        example="2025-01-03T12:34:56"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_id": "a1b2c3d4e5f6789012345678901234",
                "url": "http://localhost:9000/image/s407/1q2w3e4r/generated/abc123.png",
                "name": "generated_banana_20250103_123456.png",
                "size": 102400,
                "type": "png",
                "created_at": "2025-01-03T12:34:56"
            }
        }