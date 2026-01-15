"""
기사 관리 API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app import models, schemas
from loguru import logger

router = APIRouter(
    prefix='/articles',
    tags=['articles']
)


@router.get('/', response_model=schemas.ArticleListResponse)
async def list_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    source: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    기사 목록 조회
    
    - skip: 건너뛸 개수
    - limit: 최대 조회 개수
    - source: 출처 필터
    - category: 카테고리 필터
    """
    query = db.query(models.Article)
    
    # 필터 적용
    if source:
        query = query.filter(models.Article.source == source)
    if category:
        query = query.filter(models.Article.category == category)
    
    # 총 개수
    total = query.count()
    
    # 페이지네이션
    articles = query.order_by(
        models.Article.published_date.desc().nullslast(),
        models.Article.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        'total': total,
        'articles': articles
    }


@router.get('/{article_id}', response_model=schemas.ArticleResponse)
async def get_article(
    article_id: int,
    db: Session = Depends(get_db)
):
    """
    특정 기사 조회
    """
    article = db.query(models.Article).filter(
        models.Article.id == article_id
    ).first()
    
    if not article:
        raise HTTPException(status_code=404, detail='Article not found')
    
    return article


@router.post('/', response_model=schemas.ArticleResponse, status_code=201)
async def create_article(
    article: schemas.ArticleCreate,
    db: Session = Depends(get_db)
):
    """
    새 기사 등록
    """
    # 중복 URL 확인
    existing = db.query(models.Article).filter(
        models.Article.url == article.url
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail='Article with this URL already exists')
    
    # 기사 생성
    db_article = models.Article(**article.model_dump())
    db.add(db_article)
    
    try:
        db.commit()
        db.refresh(db_article)
        logger.info(f'Article created: {db_article.id}')
        return db_article
    except Exception as e:
        db.rollback()
        logger.error(f'Error creating article: {e}')
        raise HTTPException(status_code=500, detail='Failed to create article')


@router.delete('/{article_id}', status_code=204)
async def delete_article(
    article_id: int,
    db: Session = Depends(get_db)
):
    """
    기사 삭제
    """
    article = db.query(models.Article).filter(
        models.Article.id == article_id
    ).first()
    
    if not article:
        raise HTTPException(status_code=404, detail='Article not found')
    
    try:
        db.delete(article)
        db.commit()
        logger.info(f'Article deleted: {article_id}')
    except Exception as e:
        db.rollback()
        logger.error(f'Error deleting article: {e}')
        raise HTTPException(status_code=500, detail='Failed to delete article')


@router.get('/{article_id}/summaries', response_model=List[schemas.SummaryResponse])
async def get_article_summaries(
    article_id: int,
    db: Session = Depends(get_db)
):
    """
    특정 기사의 요약 이력 조회
    """
    article = db.query(models.Article).filter(
        models.Article.id == article_id
    ).first()
    
    if not article:
        raise HTTPException(status_code=404, detail='Article not found')
    
    return article.summaries
