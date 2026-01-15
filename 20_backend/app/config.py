"""
애플리케이션 설정 관리

Pydantic Settings를 사용하여 환경 변수와 설정을 통합 관리합니다.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # Database
    database_url: str = Field(
        default="postgresql://news_user:news_pass@localhost:5432/news_db",
        description="PostgreSQL 데이터베이스 연결 URL"
    )
    
    # API Server
    api_host: str = Field(default="0.0.0.0", description="API 서버 호스트")
    api_port: int = Field(default=8000, description="API 서버 포트")
    debug: bool = Field(default=True, description="디버그 모드 활성화")
    
    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000",
        description="허용된 CORS 오리진 (쉼표로 구분)"
    )
    
    # ML Models
    summarization_model_path: str = Field(
        default="../10_ml_models/outputs/summarization",
        description="요약 모델 경로"
    )
    qa_model_path: str = Field(
        default="../10_ml_models/outputs/qa",
        description="QA 모델 경로"
    )
    preload_models: bool = Field(
        default=False,
        description="서버 시작 시 모델 미리 로드"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        """CORS 오리진을 리스트로 반환"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # 환경 변수 이름 매핑 (대문자로 자동 변환)
        # DATABASE_URL, API_HOST, API_PORT 등


@lru_cache()
def get_settings() -> Settings:
    """
    설정 싱글톤 반환
    
    lru_cache를 사용하여 설정을 한 번만 로드합니다.
    """
    return Settings()


# 편의를 위한 전역 설정 인스턴스
settings = get_settings()
