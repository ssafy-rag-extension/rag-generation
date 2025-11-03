"""
이미지 생성 요청 DTO
"""
from pydantic import BaseModel, Field
from typing import Optional

class ImageGenerateRequest(BaseModel):
    """
    이미지 생성 요청 스키마
    Google Nano Banana API를 통해 이미지를 생성하기 위한 파라미터
    """
    prompt: str = Field(
        ...,
        description="이미지 생성 프롬프트",
        examples=["포근한 크리스마스 분위기의 일러스트, 눈 내리는 마을, 트리와 선물 상자, 따뜻한 조명, 포스터 스타일"]
    )

    # 선택적 파라미터
    size: Optional[str] = Field(
        default="1024x1024",
        description="이미지 크기",
        examples=["512x512", "768x768", "1024x1024"]
    )

    style: Optional[str] = Field(
        default=None,
        description="이미지 스타일 (필요시)",
        example="realistic"
    )

    count: Optional[int] = Field(
        default=1,
        description="생성할 이미지 개수",
        ge=1,
        le=4,
        example=1
    )

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "A cute banana with a smiling face",
                "size": "1024x1024",
                "style": "realistic",
                "count": 1
            }
        }