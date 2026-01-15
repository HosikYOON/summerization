"""
Pydantic 스키마 (요청/응답 데이터 검증)
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


# Article 스키마
class ArticleBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=1000)
    content: str = Field(..., min_length=10)
    url: str = Field(..., max_length=512)
    source: Optional[str] = Field(None, max_length=128)
    category: Optional[str] = Field(None, max_length=64)
    author: Optional[str] = Field(None, max_length=128)
    published_date: Optional[datetime] = None


class ArticleCreate(ArticleBase):
    """기사 생성 요청"""
    pass


class ArticleResponse(ArticleBase):
    """기사 응답"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    """기사 목록 응답"""
    total: int
    articles: List[ArticleResponse]


# Summary 스키마
class SummaryRequest(BaseModel):
    """요약 요청"""
    article_id: Optional[int] = None
    text: Optional[str] = Field(None, min_length=100)
    max_length: int = Field(128, ge=50, le=512)
    num_beams: int = Field(4, ge=1, le=10)
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_id": 1,
                "max_length": 128,
                "num_beams": 4
            }
        }


class SummaryResponse(BaseModel):
    """요약 응답"""
    id: Optional[int] = None
    article_id: Optional[int] = None
    summary_text: str
    model_name: Optional[str] = None
    model_version: Optional[str] = None
    inference_time_ms: Optional[float] = None
    rouge_1: Optional[float] = None
    rouge_2: Optional[float] = None
    rouge_l: Optional[float] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# QA 스키마
class QARequest(BaseModel):
    """질의응답 요청"""
    article_id: Optional[int] = None
    context: Optional[str] = Field(None, min_length=10)
    question: str = Field(..., min_length=3, max_length=500)
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_id": 1,
                "question": "주요 내용이 무엇인가요?"
            }
        }


class QAResponse(BaseModel):
    """질의응답 응답"""
    id: Optional[int] = None
    article_id: Optional[int] = None
    question: str
    answer: str
    confidence_score: Optional[float] = None
    answer_start: Optional[int] = None
    answer_end: Optional[int] = None
    model_name: Optional[str] = None
    inference_time_ms: Optional[float] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


#피드백 스키마
class FeedbackCreate(BaseModel):
    """피드백 생성 요청"""
    summary_id: Optional[int] = None
    qa_id: Optional[int] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)


class FeedbackResponse(BaseModel):
    """피드백 응답"""
    id: int
    summary_id: Optional[int] = None
    qa_id: Optional[int] = None
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# 통계/모니터링 스키마
class StatsResponse(BaseModel):
    """서비스 통계"""
    total_articles: int
    total_summaries: int
    total_qa_pairs: int
    avg_inference_time_ms: Optional[float] = None
    avg_rouge_l: Optional[float] = None


# 헬스체크 스키마
class HealthResponse(BaseModel):
    """헬스체크 응답"""
    status: str = "ok"
    database: str = "ok"
    models: dict = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)
