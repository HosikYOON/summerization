"""
FastAPI 메인 애플리케이션
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from prometheus_fastapi_instrumentator import Instrumentator

from app.config import settings
from app.database import get_db, engine
from app import models, schemas
from app.ml_service import model_service
from app.routers import articles, summarization, qa
from loguru import logger

# FastAPI 앱 생성
app = FastAPI(
    title='AI 뉴스 요약 및 큐레이션 플랫폼',
    description='BART/BERT 기반 뉴스 요약 및 질의응답 서비스',
    version='1.0.0',
    docs_url='/docs',
    redoc_url='/redoc'
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Prometheus 메트릭 설정
Instrumentator().instrument(app).expose(app, endpoint='/metrics')

# 라우터 등록
app.include_router(articles.router)
app.include_router(summarization.router)
app.include_router(qa.router)


@app.on_event('startup')
async def startup_event():
    """서버 시작 시 실행"""
    logger.info('Starting up News Summarization API...')
    
    # 데이터베이스 테이블 생성
    try:
        models.Base.metadata.create_all(bind=engine)
        logger.info('Database tables created/verified')
    except Exception as e:
        logger.error(f'Database initialization error: {e}')
    
    # 모델 preload (선택사항)
    try:
        if settings.preload_models:
            logger.info('Preloading ML models...')
            model_service.load_summarization_model()
            model_service.load_qa_model()
            logger.info('ML models preloaded successfully')
    except Exception as e:
        logger.warning(f'Failed to preload models: {e}')


@app.on_event('shutdown')
async def shutdown_event():
    """서버 종료 시 실행"""
    logger.info('Shutting down News Summarization API...')


@app.get('/', tags=['root'])
async def root():
    """루트 엔드포인트"""
    return {
        'message': 'AI 뉴스 요약 및 큐레이션 플랫폼 API',
        'version': '1.0.0',
        'docs': '/docs',
        'health': '/health'
    }


@app.get('/health', response_model=schemas.HealthResponse, tags=['monitoring'])
async def health_check(db: Session = Depends(get_db)):
    """
    헬스체크 엔드포인트
    
    - 데이터베이스 연결 상태
    - ML 모델 로드 상태
    """
    health = {
        'status': 'ok',
        'database': 'ok',
        'models': {},
        'timestamp': None
    }
    
    # 데이터베이스 확인
    try:
        db.execute(text("SELECT 1"))
        health['database'] = 'ok'
    except Exception as e:
        health['database'] = 'error'
        health['status'] = 'degraded'
        logger.error(f'Database health check failed: {e}')
    
    # 모델 상태 확인
    try:
        health['models'] = model_service.health_check()
    except Exception as e:
        health['status'] = 'degraded'
        logger.error(f'Model health check failed: {e}')
    
    from datetime import datetime
    health['timestamp'] = datetime.now()
    
    return health


@app.get('/stats', response_model=schemas.StatsResponse, tags=['monitoring'])
async def get_stats(db: Session = Depends(get_db)):
    """
    서비스 통계
    
    - 총 기사 수
    - 총 요약 수
    - 총 QA 쌍 수
    - 평균 추론 시간
    - 평균 ROUGE-L 점수
    """
    # 기사 수
    total_articles = db.query(func.count(models.Article.id)).scalar() or 0
    
    # 요약 수
    total_summaries = db.query(func.count(models.Summary.id)).scalar() or 0
    
    # QA 쌍 수
    total_qa_pairs = db.query(func.count(models.QAPair.id)).scalar() or 0
    
    # 평균 추론 시간
    avg_inference_time = db.query(
        func.avg(models.Summary.inference_time_ms)
    ).scalar()
    
    # 평균 ROUGE-L
    avg_rouge_l = db.query(
        func.avg(models.Summary.rouge_l)
    ).filter(models.Summary.rouge_l.isnot(None)).scalar()
    
    return {
        'total_articles': total_articles,
        'total_summaries': total_summaries,
        'total_qa_pairs': total_qa_pairs,
        'avg_inference_time_ms': round(avg_inference_time, 2) if avg_inference_time else None,
        'avg_rouge_l': round(avg_rouge_l, 4) if avg_rouge_l else None
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """전역 예외 처리"""
    logger.error(f'Unhandled exception: {exc}')
    return JSONResponse(
        status_code=500,
        content={'detail': 'Internal server error'}
    )


if __name__ == '__main__':
    import uvicorn
    
    uvicorn.run(
        'app.main:app',
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
