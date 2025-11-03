"""
이미지 생성 API 라우터
HTTP 요청/응답 처리 및 라우팅
"""
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import logging
from datetime import datetime

from ..core.database import get_db
from ..models import User
from ..schemas.image_request import ImageGenerateRequest
from ..schemas.image_generate_response import ImageGenerateResponse
from ..schemas.image_response import ImageResponse
from ..repositories import UserRepository
from ..service import ImageService, MinIOService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/images",
    tags=["Images"]
)

# 서비스 인스턴스 (의존성 주입 가능하도록 구성)
minio_service = MinIOService()
image_service = ImageService(minio_service)


async def get_current_user(
    x_user_uuid: Optional[str] = Header(None, alias="x-user-uuid"),
    db: AsyncSession = Depends(get_db)
) -> User:
    if not x_user_uuid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="x-user-uuid 헤더가 필요합니다."
        )
    
    try:
        # UUID 문자열을 bytes로 변환
        user_no = bytes.fromhex(x_user_uuid.replace("-", ""))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="유효하지 않은 사용자 UUID 형식입니다."
        )
    
    # Repository를 통해 사용자 조회
    user = await UserRepository.find_by_user_no(db, user_no)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다."
        )
    
    if user.deleted_at:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="삭제된 사용자입니다."
        )
    
    return user


@router.post("/generate", response_model=ImageGenerateResponse)
async def generate_image(
    request: ImageGenerateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        # Service Layer에 비즈니스 로직 위임
        generated_images = await image_service.generate_image(
            request=request,
            user_no=user.user_no,
            offer_no=user.offer_no,
            db=db
        )
        
        if not generated_images:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="이미지 생성에 실패했습니다."
            )
        
        return ImageGenerateResponse(
            status="success",
            message=f"{len(generated_images)}개의 이미지가 성공적으로 생성되었습니다.",
            images=generated_images,
            created_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"이미지 생성 중 비즈니스 로직 오류: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"이미지 생성 중 오류 발생: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"이미지 생성 중 오류가 발생했습니다: {str(e)}"
        )


@router.get("/{image_id}", response_model=ImageResponse)
async def get_image(
    image_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        # Service Layer에 비즈니스 로직 위임
        image_response = await image_service.get_image_by_id(image_id, db)
        
        if not image_response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="이미지를 찾을 수 없습니다."
            )
        
        return image_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"이미지 조회 중 오류 발생: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"이미지 조회 중 오류가 발생했습니다: {str(e)}"
        )
