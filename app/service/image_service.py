"""
이미지 생성 서비스
Google NanoBanana를 사용하여 이미지를 생성하고 MinIO에 업로드한 후 DB에 저장
"""
import uuid
import hashlib
import base64
from datetime import datetime
from typing import List, Optional
from PIL import Image
from io import BytesIO
import logging
import math
from google import genai
from google.genai import types

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import File
from ..repositories.file_repository import FileRepository
from ..repositories.offer_repository import OfferRepository
from ..repositories.file_category_repository import FileCategoryRepository
from ..schemas.image_request import ImageGenerateRequest
from ..schemas.image_response import ImageResponse
from ..config import settings
from .minio_service import MinIOService

logger = logging.getLogger(__name__)


class ImageService:
    """
    이미지 생성 비즈니스 로직 서비스
    """
    
    def __init__(self, minio_service: MinIOService):
        """
        Args:
            minio_service: MinIO 서비스 인스턴스
        """
        self.minio_service = minio_service
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model_name = "gemini-2.5-flash-image-preview"
    
    async def generate_image(
        self,
        request: ImageGenerateRequest,
        user_no: bytes,
        offer_no: str,
        db: AsyncSession
    ) -> List[ImageResponse]:
        """
        이미지 생성 및 저장
        """
        # OFFER 및 FILE_CATEGORY 조회
        offer = await OfferRepository.find_by_offer_no(db, offer_no)
        if not offer:
            raise ValueError(f"OFFER 테이블에 OFFER_NO '{offer_no}'가 존재하지 않습니다.")
        
        file_category = await FileCategoryRepository.find_by_name(db, "이미지")
        if not file_category:
            raise ValueError("FILE_CATEGORY 테이블에 NAME이 '이미지'인 레코드가 없습니다. 먼저 생성해주세요.")
        
        file_category_no = file_category.file_category_no
        generated_images = []
        
        for i in range(request.count):
            try:
                # Google Nano Banana로 이미지 생성
                generated_image = await self._generate_with_nanobanana(
                    prompt=request.prompt,
                    size=request.size,
                    style=request.style
                )
                
                # 이미지 파일명 및 경로 생성
                file_uuid = uuid.uuid4()
                file_name = f"generated_{file_uuid.hex}.png"
                minio_path = f"s407/1q2w3e4r/generated/{file_name}"
                
                # 파일 해시 계산
                image_byte_stream = BytesIO()
                generated_image.save(image_byte_stream, format="PNG")
                image_bytes = image_byte_stream.getvalue()
                file_hash = hashlib.sha256(image_bytes).hexdigest()
                file_size = len(image_bytes)
                
                # MinIO에 업로드
                self.minio_service.upload_image(
                    image=generated_image,
                    object_name=minio_path,
                    content_type="image/png"
                )
                
                # 이미지 URL 생성
                image_url = self.minio_service.get_image_url(minio_path)
                
                # DB에 메타데이터 저장
                file_record = File(
                    file_no=file_uuid.bytes,
                    user_no=user_no,
                    name=file_name,
                    size=file_size,
                    type="png",
                    hash=file_hash,
                    description=f"Generated image from prompt: {request.prompt[:100]}",
                    bucket=self.minio_service.bucket_name,
                    path=minio_path,
                    file_category_no=file_category_no,
                    offer_no=offer.offer_no,
                    collection_no=None,
                    source_no=None,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                
                # Repository를 통해 저장
                await FileRepository.save(db, file_record)
                
                # 응답 스키마 생성
                image_response = ImageResponse(
                    image_id=file_uuid.hex,
                    url=image_url,
                    name=file_name,
                    size=file_size,
                    type="png",
                    created_at=file_record.created_at
                )
                
                generated_images.append(image_response)
                logger.info(f"이미지 생성 및 저장 완료: {file_uuid.hex}")
                
            except Exception as e:
                logger.error(f"이미지 생성 실패 (시도 {i+1}/{request.count}): {e}", exc_info=True)
                continue
        
        return generated_images
    
    def _parse_size_to_aspect_ratio(self, size: str) -> Optional[str]:
        # 이미 aspect_ratio 형식인 경우 (예: "16:9")
        if ":" in size:
            return size
        
        # 해상도 형식인 경우 변환 시도 (예: "1024x1024")
        try:
            if "x" in size:
                width, height = map(int, size.split("x"))
                gcd = math.gcd(width, height)
                ratio_w = width // gcd
                ratio_h = height // gcd
                return f"{ratio_w}:{ratio_h}"
        except (ValueError, AttributeError):
            pass
        
        # 변환 실패 시 기본값 반환
        return None
    




    async def _generate_with_nanobanana(
        self,
        prompt: str,
        size: str = "1024x1024",
        style: Optional[str] = None
    ) -> Image.Image:
        """Generate an image by calling Google Gemini (Nano Banana)."""
        try:
            if not prompt.lower().startswith(("create", "generate", "make", "draw", "design")):
                full_prompt = f"Create a picture of {prompt}"
            else:
                full_prompt = prompt
            if style:
                full_prompt = f"{full_prompt}, style: {style}"

            aspect_ratio = self._parse_size_to_aspect_ratio(size)
            if aspect_ratio:
                full_prompt = f"{full_prompt}, aspect ratio {aspect_ratio}"

            import asyncio

            def _generate_sync():
                # types 모듈 확인
                logger.info("types module: %s", types)
                logger.info("types.Part: %s", types.Part)
                logger.info("hasattr(types.Part, 'from_text'): %s", hasattr(types.Part, 'from_text'))
                if hasattr(types.Part, 'from_text'):
                    from_text_attr = getattr(types.Part, 'from_text')
                    logger.info("types.Part.from_text type: %s, value: %s", type(from_text_attr), from_text_attr)
                    logger.info("callable(from_text_attr): %s", callable(from_text_attr))
                
                contents = None
                
                try:
                    logger.info("Attempting types.Part.from_text(text=...)")
                    part_obj = types.Part.from_text(text=full_prompt)
                    logger.info("types.Part.from_text succeeded, part_obj type: %s", type(part_obj))
                    
                    contents = [
                        types.Content(
                            role="user",
                            parts=[part_obj],
                        ),
                    ]
                    logger.info("Contents created successfully with types.Content and types.Part.from_text")
                except Exception as e1:
                    logger.error("types.Part.from_text failed: %s, type: %s", e1, type(e1), exc_info=True)
                    try:
                        logger.info("Attempting types.Part(text=...)")
                        part_obj = types.Part(text=full_prompt)
                        contents = [
                            types.Content(
                                role="user",
                                parts=[part_obj],
                            ),
                        ]
                        logger.info("Contents created with types.Part(text=...)")
                    except Exception as e2:
                        logger.error("types.Part(text=...) also failed: %s, type: %s", e2, type(e2), exc_info=True)
                        logger.warning("Falling back to string prompt")
                        contents = [full_prompt]

                config = None
                try:
                    config = types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        candidate_count=1,
                    )
                    logger.debug("GenerateContentConfig created successfully")
                except (AttributeError, TypeError) as config_error:
                    logger.debug("GenerateContentConfig unavailable: %s, type: %s", config_error, type(config_error))

                # API 호출
                try:
                    if config is not None:
                        response = self.client.models.generate_content(
                            model=self.model_name,
                            contents=contents,
                            config=config,
                        )
                    else:
                        response = self.client.models.generate_content(
                            model=self.model_name,
                            contents=contents,
                        )
                    logger.debug("API call successful, response type: %s", type(response))
                except Exception as api_error:
                    logger.error("API call failed: %s, type: %s", api_error, type(api_error))
                    logger.error("Error details: %s", str(api_error), exc_info=True)
                    raise

                if not getattr(response, "candidates", None):
                    raise ValueError("응답에 candidates가 없습니다.")
                first_candidate = response.candidates[0]
                if not getattr(first_candidate, "content", None):
                    raise ValueError("응답에 content가 없습니다.")

                parts = getattr(first_candidate.content, "parts", None)
                if not parts:
                    raise ValueError("응답에서 이미지 데이터를 찾지 못했습니다.")

                image_bytes = None
                mime_type = "image/png"

                for part in parts:
                    try:
                        inline_data = getattr(part, "inline_data", None)
                        if inline_data and getattr(inline_data, "data", None):
                            raw_data = inline_data.data
                            if isinstance(raw_data, str):
                                try:
                                    image_bytes = base64.b64decode(raw_data)
                                except Exception as decode_error:
                                    logger.debug("inline_data decode error: %s", decode_error)
                                    image_bytes = None
                                    continue
                            else:
                                image_bytes = raw_data

                            mime_attr = getattr(inline_data, "mime_type", None)
                            if mime_attr:
                                mime_type = mime_attr
                            break

                        text_attr = getattr(part, "text", None)
                        if text_attr:
                            logger.warning("Gemini returned text instead of image: %s", text_attr)
                    except AttributeError as attr_error:
                        logger.debug("part attribute access error: %s", attr_error)
                        continue

                if not image_bytes:
                    raise ValueError("응답에서 이미지 데이터를 찾지 못했습니다. Gemini가 이미지를 생성하지 않았을 수 있습니다.")

                image = Image.open(BytesIO(image_bytes))
                if image.mode != "RGB":
                    image = image.convert("RGB")
                return image

            loop = asyncio.get_event_loop()
            image = await loop.run_in_executor(None, _generate_sync)
            logger.info("Gemini API 이미지 생성 완료: %s", full_prompt)
            return image

        except Exception as e:
            logger.error("Gemini API 호출 실패: %s", e, exc_info=True)
            raise Exception(f"이미지 생성에 실패했습니다: {str(e)}")


    async def get_image_by_id(
            self,
            image_id: str,
            db: AsyncSession
        ) -> Optional[ImageResponse]:
            try:
                # hex 문자열을 bytes로 변환
                file_no = bytes.fromhex(image_id)

                # Repository를 통해 조회
                file_record = await FileRepository.find_by_file_no(db, file_no)

                if not file_record:
                    return None

                # MinIO URL 생성
                image_url = self.minio_service.get_image_url(file_record.path)

                return ImageResponse(
                    image_id=file_record.file_no.hex,
                    url=image_url,
                    name=file_record.name,
                    size=file_record.size,
                    type=file_record.type,
                    created_at=file_record.created_at
                )

            except Exception as e:
                logger.error(f"이미지 조회 실패: {e}")
                return None
