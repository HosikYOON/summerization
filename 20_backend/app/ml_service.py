"""
ML 모델 서비스 레이어
모델 로딩, 캐싱, 추론 관리
"""
import os
import time
import threading
import hashlib
from typing import Optional, Dict
from functools import lru_cache
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, AutoModelForQuestionAnswering
from loguru import logger
from cachetools import LRUCache

from app.config import settings


class ModelService:
    """ML 모델 서비스 싱글톤"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        logger.info(f'Using device: {self.device}')
        
        # 모델 경로
        self.summarization_model_path = settings.summarization_model_path
        self.qa_model_path = settings.qa_model_path
        
        # 모델 캐시
        self.summarization_model = None
        self.summarization_tokenizer = None
        self.qa_model = None
        self.qa_tokenizer = None
        
        # 결과 캐시 (최근 100개)
        self.summary_cache = LRUCache(maxsize=100)
        self.qa_cache = LRUCache(maxsize=100)
        
        # 모델 정보
        self.model_info = {
            'summarization': {
                'loaded': False,
                'model_name': None,
                'version': '1.0.0'
            },
            'qa': {
                'loaded': False,
                'model_name': None,
                'version': '1.0.0'
            }
        }
        
        # 스레드 안전성을 위한 Lock
        self._summarization_lock = threading.Lock()
        self._qa_lock = threading.Lock()
    
    def load_summarization_model(self):
        """요약 모델 로드 (스레드 안전)"""
        with self._summarization_lock:
            if self.summarization_model is not None:
                logger.info('Summarization model already loaded')
                return
        
        try:
            logger.info(f'Loading summarization model from: {self.summarization_model_path}')
            
            # 모델 존재 확인
            if not os.path.exists(self.summarization_model_path):
                logger.warning(f'Model path not found: {self.summarization_model_path}')
                logger.info('Using default pretrained model (fine-tuned for summarization)')
                model_path = 'gogamza/kobart-summarization'
            else:
                model_path = self.summarization_model_path
            
            # 토크나이저 및 모델 로드
            self.summarization_tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.summarization_model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
            self.summarization_model.to(self.device)
            self.summarization_model.eval()
            
            self.model_info['summarization']['loaded'] = True
            self.model_info['summarization']['model_name'] = model_path
            
            logger.info('Summarization model loaded successfully')
            
        except Exception as e:
            logger.error(f'Failed to load summarization model: {e}')
            raise
    
    def load_qa_model(self):
        """QA 모델 로드 (스레드 안전)"""
        with self._qa_lock:
            if self.qa_model is not None:
                logger.info('QA model already loaded')
                return
        
        try:
            logger.info(f'Loading QA model from: {self.qa_model_path}')
            
            # 모델 존재 확인
            if not os.path.exists(self.qa_model_path):
                logger.warning(f'Model path not found: {self.qa_model_path}')
                logger.info('Using default MRC model (fine-tuned for QA)')
                model_path = 'monologg/koelectra-base-v3-finetuned-korquad'
            else:
                model_path = self.qa_model_path
            
            # 토크나이저 및 모델 로드
            self.qa_tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.qa_model = AutoModelForQuestionAnswering.from_pretrained(model_path)
            self.qa_model.to(self.device)
            self.qa_model.eval()
            
            self.model_info['qa']['loaded'] = True
            self.model_info['qa']['model_name'] = model_path
            
            logger.info('QA model loaded successfully')
            
        except Exception as e:
            logger.error(f'Failed to load QA model: {e}')
            raise
    
    def generate_summary(
        self,
        text: str,
        max_length: int = 128,
        num_beams: int = 4
    ) -> Dict:
        """
        텍스트 요약 생성
        
        Args:
            text: 원본 텍스트
            max_length: 최대 요약 길이
            num_beams: 빔 서치 크기
        
        Returns:
            요약 결과 딕셔너리
        """
        # 캐시 확인 (SHA256 해시로 충돌 방지)
        cache_key = hashlib.sha256(f'{text}_{max_length}_{num_beams}'.encode()).hexdigest()[:16]
        if cache_key in self.summary_cache:
            logger.info('Returning cached summary')
            return self.summary_cache[cache_key]
        
        # 모델 로드 (lazy loading)
        if self.summarization_model is None:
            self.load_summarization_model()
        
        try:
            # 추론 시작
            start_time = time.time()
            
            # 토크나이징
            inputs = self.summarization_tokenizer(
                text,
                max_length=512,
                truncation=True,
                return_tensors='pt'
            ).to(self.device)
            
            # token_type_ids 제거 (KoBART는 사용하지 않음)
            if 'token_type_ids' in inputs:
                del inputs['token_type_ids']
            
            # 요약 생성
            with torch.no_grad():
                outputs = self.summarization_model.generate(
                    **inputs,
                    max_length=max_length,
                    num_beams=num_beams,
                    length_penalty=1.0,
                    early_stopping=True,
                    repetition_penalty=2.0,       # 반복 페널티 추가
                    no_repeat_ngram_size=3,       # 3-gram 반복 방지
                )
            
            # 디코딩
            summary = self.summarization_tokenizer.decode(
                outputs[0],
                skip_special_tokens=True
            )
            
            # 추론 시간 계산
            inference_time_ms = (time.time() - start_time) * 1000
            
            result = {
                'summary_text': summary,
                'model_name': self.model_info['summarization']['model_name'],
                'model_version': self.model_info['summarization']['version'],
                'inference_time_ms': round(inference_time_ms, 2)
            }
            
            # 캐시 저장
            self.summary_cache[cache_key] = result
            
            logger.info(f'Summary generated in {inference_time_ms:.2f}ms')
            return result
            
        except Exception as e:
            logger.error(f'Error generating summary: {e}')
            raise
    
    def answer_question(
        self,
        context: str,
        question: str
    ) -> Dict:
        """
        질의응답
        
        Args:
            context: 문맥 텍스트
            question: 질문
        
        Returns:
            답변 결과 딕셔너리
        """
        # 캐시 확인 (SHA256 해시로 충돌 방지)
        cache_key = hashlib.sha256(f'{context}_{question}'.encode()).hexdigest()[:16]
        if cache_key in self.qa_cache:
            logger.info('Returning cached QA result')
            return self.qa_cache[cache_key]
        
        # 모델 로드 (lazy loading)
        if self.qa_model is None:
            self.load_qa_model()
        
        try:
            # 추론 시작
            start_time = time.time()
            
            # 토크나이징
            inputs = self.qa_tokenizer(
                question,
                context,
                max_length=512,
                truncation=True,
                return_tensors='pt'
            ).to(self.device)
            
            # 답변 추출
            with torch.no_grad():
                outputs = self.qa_model(**inputs)
            
            # 시작/끝 위치 추출
            answer_start = torch.argmax(outputs.start_logits)
            answer_end = torch.argmax(outputs.end_logits)
            
            # 신뢰도 점수
            start_score = torch.softmax(outputs.start_logits, dim=1)[0, answer_start].item()
            end_score = torch.softmax(outputs.end_logits, dim=1)[0, answer_end].item()
            confidence = (start_score + end_score) / 2
            
            # 답변 텍스트 추출
            answer_tokens = inputs['input_ids'][0][answer_start:answer_end + 1]
            answer = self.qa_tokenizer.decode(answer_tokens, skip_special_tokens=True)
            
            # 답변이 비어있으면 기본 메시지
            if not answer.strip():
                answer = '답변을 찾을 수 없습니다.'
                confidence = 0.0
            
            # 추론 시간 계산
            inference_time_ms = (time.time() - start_time) * 1000
            
            result = {
                'answer': answer,
                'confidence_score': round(confidence, 4),
                'answer_start': answer_start.item(),
                'answer_end': answer_end.item(),
                'model_name': self.model_info['qa']['model_name'],
                'model_version': self.model_info['qa']['version'],
                'inference_time_ms': round(inference_time_ms, 2)
            }
            
            # 캐시 저장
            self.qa_cache[cache_key] = result
            
            logger.info(f'QA inference completed in {inference_time_ms:.2f}ms')
            return result
            
        except Exception as e:
            logger.error(f'Error answering question: {e}')
            raise
    
    def get_model_info(self) -> Dict:
        """모델 정보 반환"""
        return self.model_info
    
    def health_check(self) -> Dict:
        """헬스체크"""
        return {
            'summarization': self.model_info['summarization']['loaded'],
            'qa': self.model_info['qa']['loaded'],
            'device': self.device
        }


# 싱글톤 인스턴스
model_service = ModelService()
