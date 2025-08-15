#!/usr/bin/env python3
"""
Amazon Bedrock 웹 채팅 애플리케이션
Flask + Server-Sent Events를 사용한 실시간 스트리밍 채팅
모델 선택 기능 포함
"""

from flask import Flask, render_template, request, Response, jsonify
import boto3
import json
import uuid
from datetime import datetime
from typing import Iterator, List, Dict

app = Flask(__name__)

class BedrockWebChat:
    def __init__(self, region_name: str = "ap-northeast-2"):
        """
        Bedrock 클라이언트 초기화
        
        Args:
            region_name: AWS 리전 (기본값: ap-northeast-2 - 서울)
        """
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=region_name
        )
        self.bedrock_client = boto3.client(
            service_name='bedrock',
            region_name=region_name
        )
        self.region_name = region_name
        
    def get_available_models(self) -> List[Dict]:
        """
        사용 가능한 모델 목록 조회 (inference profiles만 사용)
        
        Returns:
            List[Dict]: 사용 가능한 모델 정보 리스트
        """
        try:
            # Inference profiles만 조회 (직접 호출 가능한 모델들)
            profiles_response = self.bedrock_client.list_inference_profiles()
            profiles = []
            
            for profile in profiles_response['inferenceProfileSummaries']:
                if profile['status'] == 'ACTIVE':
                    # 텍스트 생성 모델만 필터링 (임베딩 모델, 비디오 분석 모델 제외)
                    profile_name = profile['inferenceProfileName'].lower()
                    if not any(exclude in profile_name for exclude in ['embed', 'embedding', 'marengo', 'pegasus']):
                        profiles.append({
                            'id': profile['inferenceProfileId'],
                            'name': profile['inferenceProfileName'],
                            'type': 'inference_profile',
                            'provider': self._extract_provider(profile['inferenceProfileId'])
                        })
            
            # 제공업체별로 정렬
            profiles.sort(key=lambda x: (x['provider'], x['name']))
            
            return profiles
            
        except Exception as e:
            print(f"모델 목록 조회 오류: {e}")
            # 기본 모델 반환
            return [{
                'id': 'apac.amazon.nova-pro-v1:0',
                'name': 'APAC Nova Pro',
                'type': 'inference_profile',
                'provider': 'Amazon'
            }]
    
    def _extract_provider(self, model_id: str) -> str:
        """모델 ID에서 제공업체 추출"""
        if 'amazon' in model_id.lower():
            return 'Amazon'
        elif 'anthropic' in model_id.lower():
            return 'Anthropic'
        elif 'twelvelabs' in model_id.lower():
            return 'TwelveLabs'
        else:
            return 'Unknown'
        
    def stream_chat(self, message: str, model_id: str, system_prompt: str = None) -> Iterator[str]:
        """
        스트리밍 방식으로 채팅 응답 생성
        
        Args:
            message: 사용자 메시지
            model_id: 사용할 모델 ID
            system_prompt: 시스템 프롬프트 (선택사항)
            
        Yields:
            str: 스트리밍되는 응답 텍스트 조각
        """
        try:
            # 모델별로 다른 API 형식 사용
            if 'anthropic' in model_id.lower() or 'claude' in model_id.lower():
                # Claude 모델용 API 형식
                body = {
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 2000,
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "messages": [
                        {
                            "role": "user",
                            "content": message
                        }
                    ]
                }
                
                # 시스템 프롬프트가 있으면 추가
                if system_prompt:
                    body["system"] = system_prompt
                    
            else:
                # Amazon Nova 및 기타 모델용 API 형식
                messages = [
                    {
                        "role": "user",
                        "content": [{"text": message}]
                    }
                ]
                
                body = {
                    "messages": messages,
                    "inferenceConfig": {
                        "maxTokens": 2000,
                        "temperature": 0.7,
                        "topP": 0.9
                    }
                }
                
                # 시스템 프롬프트가 있으면 추가
                if system_prompt:
                    body["system"] = [{"text": system_prompt}]
            
            # 스트리밍 요청
            response = self.client.invoke_model_with_response_stream(
                modelId=model_id,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            # 스트리밍 응답 처리
            for event in response['body']:
                if 'chunk' in event:
                    chunk = json.loads(event['chunk']['bytes'].decode())
                    
                    # Claude 모델 응답 형식
                    if 'anthropic' in model_id.lower() or 'claude' in model_id.lower():
                        if chunk.get('type') == 'content_block_delta':
                            delta = chunk.get('delta', {})
                            if delta.get('type') == 'text_delta':
                                yield delta.get('text', '')
                    else:
                        # Nova 모델 응답 형식
                        if 'contentBlockDelta' in chunk:
                            delta = chunk['contentBlockDelta']
                            if 'delta' in delta and 'text' in delta['delta']:
                                yield delta['delta']['text']
                            
        except Exception as e:
            yield f"오류가 발생했습니다: {str(e)}"

# Bedrock 채팅 인스턴스 생성
bedrock_chat = BedrockWebChat()

# 시스템 프롬프트 설정
SYSTEM_PROMPT = "당신은 도움이 되는 AI 어시스턴트입니다. 한국어로 친근하고 정확한 답변을 제공해주세요."

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/models')
def get_models():
    """사용 가능한 모델 목록 API"""
    try:
        models = bedrock_chat.get_available_models()
        return jsonify({'models': models})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """채팅 메시지 처리 및 스트리밍 응답"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        model_id = data.get('model_id', 'apac.amazon.nova-pro-v1:0')
        
        if not user_message:
            return jsonify({'error': '메시지를 입력해주세요.'}), 400
        
        # 디버깅: 실제 사용되는 모델 ID 로깅
        print(f"🔍 사용자 요청 모델 ID: {model_id}")
        print(f"📝 사용자 메시지: {user_message}")
        
        def generate():
            """Server-Sent Events를 위한 응답 생성기"""
            import time
            start_time = time.time()
            
            try:
                # 모델 ID 정보를 첫 번째 청크로 전송
                yield f"data: {json.dumps({'model_info': model_id, 'type': 'model_info'})}\n\n"
                
                # 시작 시간 전송
                yield f"data: {json.dumps({'start_time': start_time, 'type': 'start_time'})}\n\n"
                
                # 스트리밍 응답 생성
                for chunk in bedrock_chat.stream_chat(user_message, model_id, SYSTEM_PROMPT):
                    # SSE 형식으로 데이터 전송
                    yield f"data: {json.dumps({'chunk': chunk, 'type': 'chunk'})}\n\n"
                
                # 완료 시간 계산 및 전송
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)  # 밀리초 단위
                
                print(f"⏱️ 응답 시간: {response_time}ms")
                
                # 완료 신호와 응답 시간 전송
                yield f"data: {json.dumps({'type': 'done', 'response_time': response_time})}\n\n"
                
            except Exception as e:
                # 오류 발생 시 오류 메시지 전송
                end_time = time.time()
                response_time = round((end_time - start_time) * 1000, 2)
                print(f"❌ 모델 호출 오류: {str(e)} (소요 시간: {response_time}ms)")
                yield f"data: {json.dumps({'error': str(e), 'type': 'error', 'response_time': response_time})}\n\n"
        
        return Response(
            generate(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Cache-Control'
            }
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """헬스 체크 엔드포인트"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    print("🚀 Amazon Bedrock 웹 채팅 서버 시작...")
    print("📱 브라우저에서 http://localhost:8080 으로 접속하세요!")
    app.run(debug=True, host='0.0.0.0', port=8080, threaded=True)
