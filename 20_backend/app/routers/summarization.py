"""
요약 API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.ml_service import model_service
from loguru import logger

router = APIRouter(
    prefix='/summarize',
    tags=['summarization']
)


@router.post('/', response_model=schemas.SummaryResponse)
async def create_summary(
    request: schemas.SummaryRequest,
    db: Session = Depends(get_db)
):
    """
    텍스트 요약 생성
    
    - article_id: 기사 ID (DB에서 조회)
    - text: 직접 입력한 텍스트 (article_id가 없을 경우)
    - max_length: 최대 요약 길이
    - num_beams: 빔 서치 크기
    """
    # 입력 검증
    if not request.article_id and not request.text:
        raise HTTPException(
            status_code=400,
            detail='Either article_id or text must be provided'
        )
    
    # 텍스트 준비
    article = None
    if request.article_id:
        article = db.query(models.Article).filter(
            models.Article.id == request.article_id
        ).first()
        
        if not article:
            raise HTTPException(status_code=404, detail='Article not found')
        
        text = article.content
    else:
        text = request.text
    
    # 요약 생성
    try:
        logger.info(f'Generating summary for {"article " + str(request.article_id) if request.article_id else "text"}')
        
        result = model_service.generate_summary(
            text=text,
            max_length=request.max_length,
            num_beams=request.num_beams
        )
        
        # DB에 저장 (article_id가 있는 경우)
        summary_obj = None
        if article:
            summary_obj = models.Summary(
                article_id=article.id,
                summary_text=result['summary_text'],
                model_name=result.get('model_name'),
                model_version=result.get('model_version'),
                inference_time_ms=result.get('inference_time_ms')
            )
            db.add(summary_obj)
            db.commit()
            db.refresh(summary_obj)
            
            logger.info(f'Summary saved to DB: {summary_obj.id}')
        
        # 응답 생성
        response = schemas.SummaryResponse(
            id=summary_obj.id if summary_obj else None,
            article_id=request.article_id,
            summary_text=result['summary_text'],
            model_name=result.get('model_name'),
            model_version=result.get('model_version'),
            inference_time_ms=result.get('inference_time_ms'),
            created_at=summary_obj.created_at if summary_obj else None
        )
        
        return response
        
    except Exception as e:
        logger.error(f'Error generating summary: {e}')
        raise HTTPException(status_code=500, detail='Failed to generate summary. Please try again later.')


@router.get('/{summary_id}', response_model=schemas.SummaryResponse)
async def get_summary(
    summary_id: int,
    db: Session = Depends(get_db)
):
    """
    저장된 요약 조회
    """
    summary = db.query(models.Summary).filter(
        models.Summary.id == summary_id
    ).first()
    
    if not summary:
        raise HTTPException(status_code=404, detail='Summary not found')
    
    return summary
