"""
요약 모델 평가 스크립트

사용법:
    python evaluate.py --model_path ./outputs/summarization --test_file test.json
"""
import argparse
import json
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from datasets import load_dataset, Dataset
import evaluate
from tqdm import tqdm
from loguru import logger
import pandas as pd


def parse_args():
    """명령줄 인자 파싱"""
    parser = argparse.ArgumentParser(description='Evaluate summarization model')
    
    parser.add_argument(
        '--model_path',
        type=str,
        required=True,
        help='Path to trained model'
    )
    parser.add_argument(
        '--test_file',
        type=str,
        default=None,
        help='Test data file (JSON)'
    )
    parser.add_argument(
        '--dataset_name',
        type=str,
        default='daekeun-ml/naver-news-summarization-ko',
        help='Dataset name from HuggingFace Hub'
    )
    parser.add_argument(
        '--max_samples',
        type=int,
        default=None,
        help='Maximum number of samples to evaluate'
    )
    parser.add_argument(
        '--batch_size',
        type=int,
        default=8,
        help='Batch size for inference'
    )
    parser.add_argument(
        '--output_file',
        type=str,
        default='evaluation_results.json',
        help='Output file for results'
    )
    
    return parser.parse_args()


def load_test_data(args):
    """테스트 데이터 로드"""
    if args.test_file:
        logger.info(f'Loading test data from file: {args.test_file}')
        with open(args.test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        dataset = Dataset.from_list(data)
    else:
        logger.info(f'Loading dataset: {args.dataset_name}')
        try:
            dataset = load_dataset(args.dataset_name, split='test')
        except:
            logger.warning('Test split not found, using validation split')
            dataset = load_dataset(args.dataset_name, split='validation')
    
    if args.max_samples:
        dataset = dataset.select(range(min(args.max_samples, len(dataset))))
    
    logger.info(f'Loaded {len(dataset)} samples')
    return dataset


def evaluate_model(args):
    """모델 평가"""
    logger.info(f'Loading model from: {args.model_path}')
    
    # 모델 및 토크나이저 로드
    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model_path)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model.to(device)
    model.eval()
    
    logger.info(f'Model loaded on {device}')
    
    # 테스트 데이터 로드
    test_dataset = load_test_data(args)
    
    # ROUGE 메트릭 로드
    rouge = evaluate.load('rouge')
    
    # 예측 수행
    predictions = []
    references = []
    
    logger.info('Generating summaries...')
    
    with torch.no_grad():
        for i in tqdm(range(0, len(test_dataset), args.batch_size)):
            batch = test_dataset[i:i+args.batch_size]
            
            # 문서 텍스트 추출
            if isinstance(batch, dict):
                documents = batch.get('document', batch.get('text', []))
                if not isinstance(documents, list):
                    documents = [documents]
                refs = batch.get('summary', batch.get('target', []))
                if not isinstance(refs, list):
                    refs = [refs]
            else:
                documents = [item['document'] for item in batch]
                refs = [item['summary'] for item in batch]
            
            # 토크나이징
            inputs = tokenizer(
                documents,
                max_length=512,
                truncation=True,
                padding=True,
                return_tensors='pt'
            ).to(device)
            
            # 요약 생성
            outputs = model.generate(
                **inputs,
                max_length=128,
                num_beams=4,
                length_penalty=1.0,
                early_stopping=True
            )
            
            # 디코딩
            decoded_preds = tokenizer.batch_decode(outputs, skip_special_tokens=True)
            
            predictions.extend(decoded_preds)
            references.extend(refs)
    
    logger.info(f'Generated {len(predictions)} summaries')
    
    # ROUGE 점수 계산
    logger.info('Computing ROUGE scores...')
    rouge_scores = rouge.compute(
        predictions=predictions,
        references=references,
        use_stemmer=False
    )
    
    # 백분율로 변환
    rouge_scores = {k: round(v * 100, 4) for k, v in rouge_scores.items()}
    
    logger.info('Evaluation Results:')
    logger.info(f'ROUGE-1: {rouge_scores["rouge1"]:.2f}')
    logger.info(f'ROUGE-2: {rouge_scores["rouge2"]:.2f}')
    logger.info(f'ROUGE-L: {rouge_scores["rougeL"]:.2f}')
    
    # 결과 저장
    results = {
        'model_path': args.model_path,
        'num_samples': len(predictions),
        'rouge_scores': rouge_scores,
        'sample_predictions': [
            {
                'reference': references[i],
                'prediction': predictions[i]
            }
            for i in range(min(10, len(predictions)))
        ]
    }
    
    with open(args.output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f'Results saved to: {args.output_file}')
    
    # 샘플 출력
    logger.info('\n=== Sample Predictions ===')
    for i in range(min(3, len(predictions))):
        logger.info(f'\n[Sample {i+1}]')
        logger.info(f'Reference: {references[i]}')
        logger.info(f'Prediction: {predictions[i]}')
    
    return rouge_scores


if __name__ == '__main__':
    args = parse_args()
    scores = evaluate_model(args)
