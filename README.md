# Amazon Bedrock 실시간 채팅 with 음성 입력

서울 리전의 Amazon Bedrock 다중 모델과 실시간 스트리밍 채팅을 할 수 있는 애플리케이션입니다.

## 🚀 애플리케이션 종류

### 1. 콘솔 채팅 (bedrock_chat.py)
터미널에서 실행하는 간단한 채팅 애플리케이션

### 2. 웹 채팅 (app.py)
브라우저에서 사용하는 실시간 웹 채팅 애플리케이션 (음성 입력 지원)

## 사전 요구사항

1. **AWS 계정 및 자격 증명 설정**
   ```bash
   aws configure
   ```
   또는 환경 변수 설정:
   ```bash
   export AWS_ACCESS_KEY_ID=your_access_key
   export AWS_SECRET_ACCESS_KEY=your_secret_key
   export AWS_DEFAULT_REGION=ap-northeast-2
   ```

2. **Bedrock 모델 액세스 권한**
   - AWS 콘솔에서 Bedrock 서비스로 이동
   - Model access 메뉴에서 Amazon Nova Pro 모델 활성화

## 설치 및 실행

1. **패키지 설치**
   ```bash
   pip install -r requirements.txt
   ```

2. **콘솔 채팅 실행**
   ```bash
   python bedrock_chat.py
   ```

3. **웹 채팅 실행**
   ```bash
   python app.py
   ```
   브라우저에서 `http://localhost:8080` 접속

## 웹 채팅 주요 기능

### 💬 채팅 기능
- ✅ 실시간 스트리밍 응답 (Server-Sent Events)
- ✅ 모던한 채팅 UI/UX
- ✅ 반응형 디자인 (모바일 지원)
- ✅ 타이핑 인디케이터
- ✅ 자동 스크롤
- ✅ Enter 키로 전송 (Shift+Enter로 줄바꿈)
- ✅ 오류 처리 및 상태 표시

### 🎤 음성 입력 기능
- ✅ **Web Speech API 기반 음성 인식**
- ✅ **한국어 음성 인식 지원**
- ✅ **실시간 음성-텍스트 변환**
- ✅ **마이크 권한 관리**
- ✅ **음성 인식 상태 표시**
- ✅ **오류 처리 및 사용자 안내**

### 🔊 음성 출력 기능 (TTS)
- ✅ **Web Speech API 기반 음성 합성**
- ✅ **한국어 음성 출력 지원**
- ✅ **음성 입력 시 AI 응답 자동 재생**
- ✅ **수동 음성 재생/중지 컨트롤**
- ✅ **음성 재생 상태 표시**
- ✅ **음성 속도 및 볼륨 최적화**

### 🤖 모델 선택 기능
- ✅ **9개의 다양한 AI 모델 지원**
- ✅ **실시간 모델 변경**
- ✅ **제공업체별 그룹화 (Amazon, Anthropic)**
- ✅ **각 응답에 사용된 모델명 표시**

### ⏱️ 응답 시간 측정 기능
- ✅ **실시간 응답 시간 측정**
- ✅ **클라이언트/서버 양쪽 측정**
- ✅ **성능별 색상 표시** (빠름/보통/느림)
- ✅ **밀리초 단위 정확한 측정**
- ✅ **모델별 성능 비교 가능**

## 지원 모델 (9개)

### Amazon Nova 시리즈
- **APAC Nova Lite**: 빠르고 효율적인 경량 모델
- **APAC Nova Micro**: 초경량 모델
- **APAC Nova Pro**: 고성능 균형 모델

### Anthropic Claude 시리즈
- **APAC Anthropic Claude 3 Haiku**: 빠른 응답 모델
- **APAC Anthropic Claude 3 Sonnet**: 균형잡힌 성능 모델
- **APAC Anthropic Claude 3.5 Sonnet**: 향상된 성능 모델
- **APAC Anthropic Claude 3.5 Sonnet v2**: 최신 버전
- **APAC Anthropic Claude 3.7 Sonnet**: 고급 성능 모델
- **APAC Claude Sonnet 4**: 최고 성능 모델

## 음성 입력 사용법

### 브라우저 지원
- **Chrome**: 완전 지원
- **Edge**: 완전 지원
- **Safari**: 부분 지원 (iOS 14.5+)
- **Firefox**: 제한적 지원

### 사용 방법
1. 🎤 버튼 클릭
2. 브라우저에서 마이크 권한 허용
3. 음성으로 메시지 말하기
4. 자동으로 텍스트 변환 및 입력
5. Enter 키 또는 전송 버튼으로 전송

### 음성 인식 팁
- **명확한 발음**: 또렷하게 말하세요
- **적절한 속도**: 너무 빠르거나 느리지 않게
- **조용한 환경**: 배경 소음을 최소화하세요
- **마이크 거리**: 30cm 이내에서 말하세요

## 음성 출력 (TTS) 사용법

### 자동 음성 재생
- 🎤 **음성 입력으로 질문**하면 AI 응답이 **자동으로 음성으로 재생**됩니다
- 응답 완료 후 0.5초 뒤에 자동 재생 시작

### 수동 음성 재생
- 각 AI 응답 하단의 🔊 버튼을 클릭하여 언제든 음성으로 들을 수 있습니다
- 재생 중에는 ⏸️ 버튼으로 변경되며, 클릭하면 중지됩니다
- 재생 상태가 실시간으로 표시됩니다

### TTS 설정
- **언어**: 한국어 (ko-KR)
- **속도**: 0.9배속 (자연스러운 속도)
- **음성 높낮이**: 기본값
- **볼륨**: 80% (적절한 크기)

## 기술 스택

### 백엔드
- **Flask**: 웹 프레임워크
- **boto3**: AWS SDK
- **Server-Sent Events**: 실시간 스트리밍

### 프론트엔드
- **Vanilla JavaScript**: 프레임워크 없는 순수 JS
- **Web Speech API**: 브라우저 음성 인식
- **CSS3**: 모던 스타일링 (Flexbox, Grid, Animations)
- **EventSource API**: SSE 클라이언트

## 주요 기능

- ✅ 서울 리전(ap-northeast-2) 사용
- ✅ Amazon Nova Pro 모델 활용 (APAC inference profile)
- ✅ 실시간 스트리밍 응답
- ✅ 한국어 친화적 인터페이스
- ✅ 음성 입력 지원
- ✅ 다중 모델 선택
- ✅ 오류 처리 및 예외 상황 대응

## 코드 구조

### 콘솔 애플리케이션
- `BedrockChat` 클래스: Bedrock 클라이언트 관리 및 스트리밍 채팅 기능
- `stream_chat()` 메서드: 스트리밍 방식으로 응답 생성
- `main()` 함수: 사용자 인터페이스 및 채팅 루프

### 웹 애플리케이션
- `BedrockWebChat` 클래스: 웹용 Bedrock 클라이언트
- Flask 라우트:
  - `/`: 메인 채팅 페이지
  - `/chat`: 채팅 API (POST, SSE 응답)
  - `/models`: 사용 가능한 모델 목록 API
  - `/health`: 헬스 체크
- `templates/index.html`: 채팅 UI (음성 입력 포함)

## 설정 옵션

코드에서 다음 설정을 변경할 수 있습니다:

```python
# 모델 파라미터 조정
"inferenceConfig": {
    "maxTokens": 2000,      # 최대 토큰 수
    "temperature": 0.7,     # 창의성 (0.0-1.0)
    "topP": 0.9            # 다양성 (0.0-1.0)
}
```

```javascript
// 음성 인식 설정
this.recognition.continuous = false;    # 연속 인식 여부
this.recognition.interimResults = true; # 중간 결과 표시
this.recognition.lang = 'ko-KR';       # 언어 설정
```

## 문제 해결

### AWS 관련
- **권한 오류**: AWS 자격 증명과 Bedrock 모델 액세스 권한을 확인하세요
- **리전 오류**: 서울 리전(ap-northeast-2)에서 Nova Pro 모델이 사용 가능한지 확인하세요
- **네트워크 오류**: 인터넷 연결과 AWS 서비스 상태를 확인하세요
- **모델 호출 오류**: APAC inference profile (`apac.amazon.nova-pro-v1:0`)을 사용하고 있는지 확인하세요

### 음성 인식 관련
- **마이크 권한 오류**: 브라우저 설정에서 마이크 권한을 허용하세요
- **음성 인식 안됨**: 지원되는 브라우저(Chrome, Edge)를 사용하세요
- **인식 정확도 낮음**: 조용한 환경에서 명확하게 발음하세요
- **네트워크 오류**: 음성 인식은 인터넷 연결이 필요합니다

## 포트 변경

웹 애플리케이션의 포트를 변경하려면 `app.py` 파일의 마지막 줄을 수정하세요:

```python
app.run(debug=True, host='0.0.0.0', port=8080, threaded=True)  # 포트를 8080으로 변경
```

## 보안 고려사항

- **HTTPS 필요**: 프로덕션 환경에서는 HTTPS를 사용하세요 (음성 인식 API 요구사항)
- **마이크 권한**: 사용자가 명시적으로 마이크 권한을 허용해야 합니다
- **데이터 처리**: 음성 데이터는 브라우저에서 직접 처리되며 서버로 전송되지 않습니다
