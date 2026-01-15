"""
질의응답(QA) API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.ml_service import model_service
from loguru import logger

router = APIRouter(
    prefix='/qa',
    tags=['qa']
)


@router.post('/', response_model=schemas.QAResponse)
async def answer_question(
    request: schemas.QARequest,
    db: Session = Depends(get_db)
):
    """
    질의응답
    
    - article_id: 기사 ID (DB에서 조회)
    - context: 직접 입력한 문맥 텍스트 (article_id가 없을 경우)
    - question: 질문
    """
    # 입력 검증
    if not request.article_id and not request.context:
        raise HTTPException(
            status_code=400,
            detail='Either article_id or context must be provided'
        )
    
    if not request.question:
        raise HTTPException(status_code=400, detail='Question is required')
    
    # 문맥 준비
    article = None
    if request.article_id:
        article = db.query(models.Article).filter(
            models.Article.id == request.article_id
        ).first()
        
        if not article:
            raise HTTPException(status_code=404, detail='Article not found')
        
        context = article.content
    else:
        context = request.context
    
    # 질의응답 수행
    try:
        logger.info(f'Answering question for {"article " + str(request.article_id) if request.article_id else "context"}')
        
        result = model_service.answer_question(
            context=context,
            question=request.question
        )
        
        # DB에 저장 (article_id가 있는 경우)
        qa_obj = None
        if article:
            qa_obj = models.QAPair(
                article_id=article.id,
                question=request.question,
                answer=result['answer'],
                answer_start=result.get('answer_start'),
                answer_end=result.get('answer_end'),
                confidence_score=result.get('confidence_score'),
                model_name=result.get('model_name'),
                model_version=result.get('model_version')
            )
            db.add(qa_obj)
            db.commit()
            db.refresh(qa_obj)
            
            logger.info(f'QA pair saved to DB: {qa_obj.id}')
        
        # 응답 생성
        response = schemas.QAResponse(
            id=qa_obj.id if qa_obj else None,
            article_id=request.article_id,
            question=request.question,
            answer=result['answer'],
            confidence_score=result.get('confidence_score'),
            answer_start=result.get('answer_start'),
            answer_end=result.get('answer_end'),
            model_name=result.get('model_name'),
            inference_time_ms=result.get('inference_time_ms'),
            created_at=qa_obj.created_at if qa_obj else None
        )
        
        return response
        
    except Exception as e:
        logger.error(f'Error answering question: {e}')
        raise HTTPException(status_code=500, detail=f'Failed to answer question: {str(e)}')


@router.get('/{qa_id}', response_model=schemas.QAResponse)
async def get_qa(
    qa_id: int,
    db: Session = Depends(get_db)
):
    """
    저장된 QA 쌍 조회
    """
    qa = db.query(models.QAPair).filter(
        models.QAPair.id == qa_id
    ).first()
    
    if not qa:
        raise HTTPException(status_code=404, detail='QA pair not found')
    
    # inference_time_ms 추가 (모델에 없으므로 None)
    response_data = {
        **{k: getattr(qa, k) for k in ['id', 'article_id', 'question', 'answer', 
                                         'confidence_score', 'answer_start', 'answer_end',
                                         'model_name', 'created_at']},
        'inference_time_ms': None
    }
    
    return schemas.QAResponse(**response_data)
