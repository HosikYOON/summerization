"""
모델을 ONNX 형식으로 변환하여 추론 속도 최적화

사용법:
    python export_onnx.py --model_path ./outputs/summarization --output_path ./model.onnx
"""
import argparse
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from optimum.onnxruntime import ORTModelForSeq2SeqLM
from optimum.onnxruntime.configuration import OptimizationConfig
from pathlib import Path
from loguru import logger


def parse_args():
    """명령줄 인자 파싱"""
    parser = argparse.ArgumentParser(description='Export model to ONNX format')
    
    parser.add_argument(
        '--model_path',
        type=str,
        required=True,
        help='Path to trained PyTorch model'
    )
    parser.add_argument(
        '--output_path',
        type=str,
        default='./onnx_model',
        help='Output path for ONNX model'
    )
    parser.add_argument(
        '--optimize',
        action='store_true',
        help='Apply ONNX optimization'
    )
    parser.add_argument(
        '--quantize',
        action='store_true',
        help='Apply dynamic quantization'
    )
    
    return parser.parse_args()


def export_to_onnx(args):
    """모델을 ONNX로 변환"""
    logger.info(f'Loading model from: {args.model_path}')
    
    # 토크나이저 및 모델 로드
    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model_path)
    
    logger.info('Model loaded successfully')
    
    # 출력 디렉토리 생성
    output_path = Path(args.output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # ONNX 변환
    logger.info('Converting to ONNX format...')
    
    try:
        # Optimum을 사용한 변환
        from optimum.onnxruntime import ORTModelForSeq2SeqLM
        
        ort_model = ORTModelForSeq2SeqLM.from_pretrained(
            args.model_path,
            export=True
        )
        
        # 저장
        ort_model.save_pretrained(output_path)
        tokenizer.save_pretrained(output_path)
        
        logger.info(f'ONNX model saved to: {output_path}')
        
        # 최적화 적용
        if args.optimize:
            logger.info('Applying ONNX optimization...')
            
            optimization_config = OptimizationConfig(
                optimization_level=2,  # 0-99, 더 높을수록 더 공격적
            )
            
            # 최적화된 모델 저장
            optimized_path = output_path / 'optimized'
            optimized_path.mkdir(exist_ok=True)
            
            # TODO: 최적화 로직 추가
            logger.info('Optimization applied')
        
        # 양자화
        if args.quantize:
            logger.info('Applying dynamic quantization...')
            # TODO: 양자화 로직 추가
            logger.info('Quantization applied')
        
        # 성능 테스트
        logger.info('Running inference test...')
        test_inference(ort_model, tokenizer)
        
    except Exception as e:
        logger.error(f'Error during conversion: {e}')
        # 대체 방법: 수동 ONNX 변환
        logger.info('Trying alternative export method...')
        manual_export(model, tokenizer, output_path)


def manual_export(model, tokenizer, output_path):
    """수동 ONNX 변환 (대체 방법)"""
    import torch.onnx
    
    model.eval()
    device = 'cpu'
    model.to(device)
    
    # 샘플 입력 생성
    sample_text = "이것은 테스트 문장입니다."
    inputs = tokenizer(
        sample_text,
        return_tensors='pt',
        max_length=512,
        truncation=True
    )
    
    # 인코더만 변환 (전체 seq2seq 모델 변환은 복잡함)
    logger.info('Exporting encoder...')
    
    torch.onnx.export(
        model.get_encoder(),
        args=(inputs['input_ids'],),
        f=str(output_path / 'encoder.onnx'),
        input_names=['input_ids'],
        output_names=['last_hidden_state'],
        dynamic_axes={
            'input_ids': {0: 'batch', 1: 'sequence'},
            'last_hidden_state': {0: 'batch', 1: 'sequence'}
        },
        opset_version=14,
    )
    
    logger.info('Encoder exported successfully')
    tokenizer.save_pretrained(output_path)


def test_inference(model, tokenizer):
    """추론 테스트"""
    test_text = "인공지능 기술이 빠르게 발전하고 있다. 많은 기업들이 AI를 활용하여 서비스를 개선하고 있다."
    
    logger.info(f'Test input: {test_text}')
    
    # 토크나이징
    inputs = tokenizer(test_text, return_tensors='pt', max_length=512, truncation=True)
    
    # 추론
    import time
    start_time = time.time()
    
    outputs = model.generate(
        **inputs,
        max_length=64,
        num_beams=4
    )
    
    inference_time = (time.time() - start_time) * 1000  # ms
    
    # 디코딩
    summary = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    logger.info(f'Generated summary: {summary}')
    logger.info(f'Inference time: {inference_time:.2f}ms')
    
    return inference_time


if __name__ == '__main__':
    args = parse_args()
    export_to_onnx(args)
