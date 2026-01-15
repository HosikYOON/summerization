"""
한국어 뉴스 요약 모델 학습 스크립트 (BART 기반)

사용법:
    python train.py --model_name gogamza/kobart-base-v2 --epochs 3
"""
import os
import argparse
import torch
from datetime import datetime
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    Seq2SeqTrainingArguments,
    Seq2SeqTrainer,
    DataCollatorForSeq2Seq,
)
import evaluate
import numpy as np
from loguru import logger


def parse_args():
    """명령줄 인자 파싱"""
    parser = argparse.ArgumentParser(description='Train Korean news summarization model')
    
    parser.add_argument(
        '--model_name',
        type=str,
        default='gogamza/kobart-base-v2',
        help='Pretrained model name or path'
    )
    parser.add_argument(
        '--dataset_name',
        type=str,
        default='daekeun-ml/naver-news-summarization-ko',
        help='Dataset name from HuggingFace Hub (or use local data)'
    )
    parser.add_argument(
        '--output_dir',
        type=str,
        default='./outputs/summarization',
        help='Output directory for model checkpoints'
    )
    parser.add_argument(
        '--epochs',
        type=int,
        default=3,
        help='Number of training epochs'
    )
    parser.add_argument(
        '--batch_size',
        type=int,
        default=8,
        help='Training batch size'
    )
    parser.add_argument(
        '--learning_rate',
        type=float,
        default=5e-5,
        help='Learning rate'
    )
    parser.add_argument(
        '--max_input_length',
        type=int,
        default=512,
        help='Maximum input token length'
    )
    parser.add_argument(
        '--max_target_length',
        type=int,
        default=128,
        help='Maximum target summary length'
    )
    parser.add_argument(
        '--use_wandb',
        action='store_true',
        help='Use Weights & Biases for logging'
    )
    
    return parser.parse_args()


def load_data(args, tokenizer):
    """데이터셋 로드 및 전처리"""
    logger.info(f'Loading dataset: {args.dataset_name}')
    
    try:
        # HuggingFace Hub에서 데이터셋 로드
        dataset = load_dataset(args.dataset_name)
        logger.info(f'Dataset loaded: {dataset}')
    except Exception as e:
        logger.warning(f'Failed to load from HuggingFace Hub, using mock data. Error: {e}')
        # 샘플 데이터 (실제로는 DB에서 가져오거나 파일에서 로드)
        dataset = {
            'train': [
                {
                    'document': '오늘 서울 날씨는 맑고 기온이 영상 15도까지 올라갈 것으로 예상됩니다...',
                    'summary': '서울 날씨 맑음, 최고 기온 15도'
                }
            ] * 100,
            'validation': [
                {
                    'document': '정부가 새로운 경제 정책을 발표했습니다...',
                    'summary': '정부 신규 경제정책 발표'
                }
            ] * 20,
        }
        from datasets import Dataset, DatasetDict
        dataset = DatasetDict({
            'train': Dataset.from_list(dataset['train']),
            'validation': Dataset.from_list(dataset['validation'])
        })
    
    def preprocess_function(examples):
        """토크나이저 전처리"""
        # 입력: 원문
        inputs = examples['document']
        # 타겟: 요약문
        targets = examples['summary']
        
        # 토크나이징
        model_inputs = tokenizer(
            inputs,
            max_length=args.max_input_length,
            truncation=True,
            padding='max_length'
        )
        
        # 타겟 토크나이징
        labels = tokenizer(
            targets,
            max_length=args.max_target_length,
            truncation=True,
            padding='max_length'
        )
        
        model_inputs['labels'] = labels['input_ids']
        return model_inputs
    
    # 전처리 적용
    tokenized_dataset = dataset.map(
        preprocess_function,
        batched=True,
        remove_columns=dataset['train'].column_names
    )
    
    return tokenized_dataset


def get_compute_metrics(tokenizer):
    """
    ROUGE 스코어 계산 함수 생성
    
    클로저 패턴을 사용하여 tokenizer를 안전하게 전달
    """
    def compute_metrics(eval_pred):
        """ROUGE 스코어 계산"""
        rouge = evaluate.load('rouge')
        
        predictions, labels = eval_pred
        
        # -100을 패딩 토큰으로 처리
        labels = np.where(labels != -100, labels, tokenizer.pad_token_id)
        
        # 디코딩
        decoded_preds = tokenizer.batch_decode(predictions, skip_special_tokens=True)
        decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
        
        # ROUGE 계산
        result = rouge.compute(
            predictions=decoded_preds,
            references=decoded_labels,
            use_stemmer=False
        )
        
        # 백분율로 변환
        result = {k: round(v * 100, 2) for k, v in result.items()}
        
        return result
    
    return compute_metrics


def train(args):
    """모델 학습"""
    logger.info('Starting training...')
    logger.info(f'Arguments: {args}')
    
    # GPU 확인
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f'Using device: {device}')
    
    # 토크나이저 로드
    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    logger.info(f'Tokenizer loaded: {args.model_name}')
    
    # 모델 로드
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model_name)
    logger.info(f'Model loaded: {args.model_name}')
    
    # 데이터셋 로드
    tokenized_dataset = load_data(args, tokenizer)
    
    # Data collator
    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        model=model
    )
    
    # 학습 인자 설정
    training_args = Seq2SeqTrainingArguments(
        output_dir=args.output_dir,
        evaluation_strategy='epoch',
        save_strategy='epoch',
        learning_rate=args.learning_rate,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        num_train_epochs=args.epochs,
        weight_decay=0.01,
        save_total_limit=3,
        load_best_model_at_end=True,
        metric_for_best_model='rouge1',
        predict_with_generate=True,
        fp16=torch.cuda.is_available(),
        logging_dir=f'{args.output_dir}/logs',
        logging_steps=100,
        report_to='wandb' if args.use_wandb else 'none',
        run_name=f'kobart-summarization-{datetime.now().strftime("%Y%m%d_%H%M%S")}',
    )
    
    # Trainer 초기화
    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset['train'],
        eval_dataset=tokenized_dataset['validation'],
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=get_compute_metrics(tokenizer),
    )
    
    # 학습 시작
    logger.info('Training started...')
    train_result = trainer.train()
    
    # 결과 저장
    trainer.save_model()
    tokenizer.save_pretrained(args.output_dir)
    
    # 메트릭 저장
    metrics = train_result.metrics
    trainer.log_metrics('train', metrics)
    trainer.save_metrics('train', metrics)
    
    logger.info('Training completed!')
    logger.info(f'Model saved to: {args.output_dir}')
    
    # 최종 평가
    logger.info('Running final evaluation...')
    eval_metrics = trainer.evaluate()
    trainer.log_metrics('eval', eval_metrics)
    trainer.save_metrics('eval', eval_metrics)
    
    logger.info(f'Evaluation metrics: {eval_metrics}')
    
    return trainer, eval_metrics


if __name__ == '__main__':
    args = parse_args()
    trainer, metrics = train(args)
