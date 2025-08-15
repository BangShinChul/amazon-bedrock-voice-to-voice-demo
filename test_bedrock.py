#!/usr/bin/env python3
"""
Bedrock 연결 테스트 스크립트
"""

import boto3
import json

def test_bedrock_connection():
    try:
        print("🔍 Bedrock 연결 테스트 시작...")
        
        # Bedrock 클라이언트 생성
        client = boto3.client(
            service_name='bedrock-runtime',
            region_name='ap-northeast-2'
        )
        
        print("✅ Bedrock 클라이언트 생성 성공")
        
        # APAC 리전용 Nova Pro inference profile 사용
        model_id = "apac.amazon.nova-pro-v1:0"
        
        body = {
            "messages": [
                {
                    "role": "user",
                    "content": [{"text": "안녕하세요! 간단한 인사말을 해주세요."}]
                }
            ],
            "inferenceConfig": {
                "maxTokens": 100,
                "temperature": 0.7,
                "topP": 0.9
            }
        }
        
        print(f"📡 모델 호출 시도: {model_id}")
        
        # 스트리밍 요청
        response = client.invoke_model_with_response_stream(
            modelId=model_id,
            body=json.dumps(body),
            contentType="application/json"
        )
        
        print("✅ 모델 호출 성공! 응답 수신 중...")
        print("🤖 Nova Pro: ", end="", flush=True)
        
        # 스트리밍 응답 처리
        for event in response['body']:
            if 'chunk' in event:
                chunk = json.loads(event['chunk']['bytes'].decode())
                
                if 'contentBlockDelta' in chunk:
                    delta = chunk['contentBlockDelta']
                    if 'delta' in delta and 'text' in delta['delta']:
                        print(delta['delta']['text'], end="", flush=True)
        
        print("\n✅ 테스트 완료!")
        
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        print(f"오류 타입: {type(e).__name__}")
        
        # 더 자세한 오류 정보
        if hasattr(e, 'response'):
            print(f"HTTP 상태 코드: {e.response.get('ResponseMetadata', {}).get('HTTPStatusCode')}")
            print(f"오류 코드: {e.response.get('Error', {}).get('Code')}")
            print(f"오류 메시지: {e.response.get('Error', {}).get('Message')}")

if __name__ == "__main__":
    test_bedrock_connection()
