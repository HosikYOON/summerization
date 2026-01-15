# -*- coding: utf-8 -*-
"""
Scrapy 파이프라인: 데이터 정제 및 데이터베이스 저장
"""
import re
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, TIMESTAMP
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import IntegrityError
from scrapy.exceptions import DropItem
import logging

Base = declarative_base()


class Article(Base):
    """기사 모델"""
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True)
    url = Column(String(512), unique=True, nullable=False)
    title = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    published_date = Column(TIMESTAMP)
    source = Column(String(128))
    category = Column(String(64))
    author = Column(String(128))
    crawled_at = Column(TIMESTAMP, default=datetime.now)
    created_at = Column(TIMESTAMP, default=datetime.now)
    updated_at = Column(TIMESTAMP, default=datetime.now, onupdate=datetime.now)


class DataCleaningPipeline:
    """데이터 정제 파이프라인"""
    
    def process_item(self, item, spider):
        """아이템 정제"""
        
        # 제목 정제
        if item.get('title'):
            item['title'] = self.clean_text(item['title'])
        
        # 본문 정제
        if item.get('content'):
            item['content'] = self.clean_content(item['content'])
            
            # 본문이 너무 짧으면 스킵 (최소 100자)
            if len(item['content']) < 100:
                spider.logger.warning(f"Content too short: {item['url']}")
                raise DropItem(f"Content too short: {item['url']}")
        
        # URL 정규화
        if item.get('url'):
            item['url'] = item['url'].split('#')[0].split('?')[0]
        
        return item
    
    def clean_text(self, text):
        """텍스트 정제"""
        if not text:
            return text
        
        # HTML 태그 제거
        text = re.sub(r'<[^>]+>', '', text)
        
        # 연속된 공백 제거
        text = re.sub(r'\s+', ' ', text)
        
        # 특수문자 정리
        text = text.replace('\xa0', ' ')
        text = text.replace('\u200b', '')
        
        return text.strip()
    
    def clean_content(self, content):
        """본문 정제"""
        if not content:
            return content
        
        # 기본 텍스트 정제
        content = self.clean_text(content)
        
        # 광고/푸터 문구 제거 패턴
        patterns_to_remove = [
            r'저작권자 ⓒ.*',
            r'무단 전재.*',
            r'Copyright.*',
            r'All rights reserved.*',
            r'기자 [\w가-힣]+@.*',
        ]
        
        for pattern in patterns_to_remove:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE)
        
        # 연속된 줄바꿈 정리
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip()


class DatabasePipeline:
    """데이터베이스 저장 파이프라인"""
    
    def __init__(self):
        self.engine = None
        self.session = None
    
    def open_spider(self, spider):
        """스파이더 시작시 DB 연결"""
        # 환경변수에서 DB URL 가져오기
        database_url = os.getenv(
            'DATABASE_URL',
            'postgresql://news_user:news_pass@localhost:5432/news_db'
        )
        
        spider.logger.info(f'Connecting to database...')
        
        try:
            self.engine = create_engine(database_url)
            Base.metadata.create_all(self.engine)
            Session = sessionmaker(bind=self.engine)
            self.session = Session()
            spider.logger.info('Database connection established')
        except Exception as e:
            spider.logger.error(f'Failed to connect to database: {e}')
            raise
    
    def close_spider(self, spider):
        """스파이더 종료시 DB 연결 해제"""
        if self.session:
            self.session.close()
        if self.engine:
            self.engine.dispose()
        spider.logger.info('Database connection closed')
    
    def process_item(self, item, spider):
        """아이템을 데이터베이스에 저장"""
        article = Article(
            url=item.get('url'),
            title=item.get('title'),
            content=item.get('content'),
            published_date=item.get('published_date'),
            source=item.get('source'),
            category=item.get('category'),
            author=item.get('author'),
            crawled_at=item.get('crawled_at', datetime.now())
        )
        
        try:
            self.session.add(article)
            self.session.commit()
            spider.logger.info(f'Article saved: {item.get("title")}')
        except IntegrityError:
            self.session.rollback()
            spider.logger.info(f'Article already exists: {item.get("url")}')
        except Exception as e:
            self.session.rollback()
            spider.logger.error(f'Error saving article: {e}')
            raise
        
        return item

