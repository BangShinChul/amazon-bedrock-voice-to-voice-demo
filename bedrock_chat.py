#!/usr/bin/env python3
"""
Amazon Bedrock 실시간 스트리밍 채팅
서울 리전(ap-northeast-2) 사용
모델 선택 기능 포함
"""

import boto3
import json
import sys
from typing import Iterator, List, Dict

class BedrockChat:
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
            print("🔍 사용 가능한 모델을 조회하고 있습니다...")
            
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
            print(f"❌ 모델 목록 조회 오류: {e}")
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

def select_model(models: List[Dict]) -> Dict:
    """
    사용자가 모델을 선택할 수 있도록 하는 함수
    
    Args:
        models: 사용 가능한 모델 리스트
        
    Returns:
        Dict: 선택된 모델 정보
    """
    print("\n📋 사용 가능한 모델 목록:")
    print("=" * 80)
    
    # 제공업체별로 그룹화하여 표시
    current_provider = None
    for i, model in enumerate(models, 1):
        if model['provider'] != current_provider:
            current_provider = model['provider']
            print(f"\n🏢 {current_provider}")
            print("-" * 40)
        
        model_type_icon = "🔧" if model['type'] == 'inference_profile' else "🧠"
        print(f"{i:2d}. {model_type_icon} {model['name']}")
    
    print("\n" + "=" * 80)
    
    while True:
        try:
            choice = input(f"모델을 선택하세요 (1-{len(models)}): ").strip()
            
            if not choice:
                continue
                
            choice_num = int(choice)
            if 1 <= choice_num <= len(models):
                selected_model = models[choice_num - 1]
                print(f"✅ 선택된 모델: {selected_model['name']}")
                return selected_model
            else:
                print(f"❌ 1부터 {len(models)} 사이의 숫자를 입력해주세요.")
                
        except ValueError:
            print("❌ 숫자를 입력해주세요.")
        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            sys.exit(0)

def main():
    """메인 채팅 루프"""
    print("🤖 Amazon Bedrock 채팅봇 (서울 리전)")
    print("=" * 50)
    
    # Bedrock 채팅 인스턴스 생성
    chat = BedrockChat()
    
    # 사용 가능한 모델 조회
    models = chat.get_available_models()
    
    if not models:
        print("❌ 사용 가능한 모델이 없습니다.")
        return
    
    # 모델 선택
    selected_model = select_model(models)
    
    # 시스템 프롬프트 설정
    system_prompt = "당신은 도움이 되는 AI 어시스턴트입니다. 한국어로 친근하고 정확한 답변을 제공해주세요."
    
    print(f"\n💬 {selected_model['name']}와 채팅을 시작합니다!")
    print("종료하려면 'quit', 'exit', '종료', '나가기'를 입력하거나 Ctrl+C를 누르세요.")
    print("모델을 변경하려면 '/model'을 입력하세요.\n")
    
    while True:
        try:
            # 사용자 입력 받기
            user_input = input("👤 You: ").strip()
            
            # 종료 명령어 확인
            if user_input.lower() in ['quit', 'exit', '종료', '나가기']:
                print("채팅을 종료합니다. 안녕히 가세요! 👋")
                break
            
            # 모델 변경 명령어
            if user_input.lower() == '/model':
                print("\n🔄 모델을 변경합니다...")
                selected_model = select_model(models)
                print(f"\n💬 {selected_model['name']}로 변경되었습니다!")
                continue
                
            if not user_input:
                continue
                
            # AI 응답 시작
            print(f"🤖 {selected_model['name']}: ", end="", flush=True)
            
            # 응답 시간 측정 시작
            import time
            start_time = time.time()
            
            # 스트리밍 응답 출력
            full_response = ""
            for chunk in chat.stream_chat(user_input, selected_model['id'], system_prompt):
                print(chunk, end="", flush=True)
                full_response += chunk
            
            # 응답 시간 계산
            end_time = time.time()
            response_time = round((end_time - start_time) * 1000, 2)  # 밀리초 단위
            time_in_seconds = round(response_time / 1000, 2)
            
            # 응답 시간에 따른 색상 표시 (ANSI 색상 코드)
            if response_time <= 2000:
                time_color = "\033[92m"  # 녹색 (빠름)
                time_status = "빠름"
            elif response_time <= 5000:
                time_color = "\033[93m"  # 노란색 (보통)
                time_status = "보통"
            else:
                time_color = "\033[91m"  # 빨간색 (느림)
                time_status = "느림"
            
            reset_color = "\033[0m"  # 색상 리셋
            
            print(f"\n{time_color}⏱️ 응답 시간: {time_in_seconds}초 ({response_time}ms) - {time_status}{reset_color}\n")
            
        except KeyboardInterrupt:
            print("\n\n채팅을 종료합니다. 안녕히 가세요! 👋")
            break
        except Exception as e:
            print(f"\n오류가 발생했습니다: {e}")
            print("다시 시도해주세요.\n")

if __name__ == "__main__":
    main()
