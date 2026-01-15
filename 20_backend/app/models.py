"""
SQLAlchemy 데이터베이스 모델
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Article(Base):
    """뉴스 기사 모델"""
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(512), unique=True, nullable=False, index=True)
    title = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    published_date = Column(DateTime, index=True)
    source = Column(String(128), index=True)
    category = Column(String(64), index=True)
    author = Column(String(128))
    crawled_at = Column(DateTime, server_default=func.now())
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # 관계
    summaries = relationship('Summary', back_populates='article', cascade='all, delete-orphan')
    qa_pairs = relationship('QAPair', back_populates='article', cascade='all, delete-orphan')


class Summary(Base):
    """요약 결과 모델"""
    __tablename__ = 'summaries'
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey('articles.id', ondelete='CASCADE'), nullable=False, index=True)
    summary_text = Column(Text, nullable=False)
    model_name = Column(String(128))
    model_version = Column(String(64))
    rouge_1 = Column(Float)
    rouge_2 = Column(Float)
    rouge_l = Column(Float)
    inference_time_ms = Column(Float)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    
    # 관계
    article = relationship('Article', back_populates='summaries')


class QAPair(Base):
    """질의응답 쌍 모델"""
    __tablename__ = 'qa_pairs'
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey('articles.id', ondelete='CASCADE'), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    answer_start = Column(Integer)
    answer_end = Column(Integer)
    confidence_score = Column(Float)
    model_name = Column(String(128))
    model_version = Column(String(64))
    created_at = Column(DateTime, server_default=func.now(), index=True)
    
    # 관계
    article = relationship('Article', back_populates='qa_pairs')


class UserFeedback(Base):
    """사용자 피드백 모델 (선택사항)"""
    __tablename__ = 'user_feedback'
    
    id = Column(Integer, primary_key=True, index=True)
    summary_id = Column(Integer, ForeignKey('summaries.id', ondelete='SET NULL'))
    qa_id = Column(Integer, ForeignKey('qa_pairs.id', ondelete='SET NULL'))
    rating = Column(Integer)  # 1-5
    comment = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
