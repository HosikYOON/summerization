"""
데이터베이스 연결 및 세션 관리
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool

from app.config import settings

# 엔진 생성
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # 연결 상태 확인
    echo=settings.debug,  # SQL 로그 출력 (디버그 모드시 True)
)

# 세션 팩토리
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base 클래스
Base = declarative_base()


def get_db():
    """
    데이터베이스 세션 의존성
    
    FastAPI의 Depends()와 함께 사용
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
