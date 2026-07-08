# 🤖 AI 구매 발주 에이전트

> AWS Bedrock Claude, React, 서버리스 아키텍처 기반 AI 기반 지능형 구매 및 재고 관리 시스템

[![AWS](https://img.shields.io/badge/AWS-Serverless-orange)](https://aws.amazon.com/)
[![Bedrock](https://img.shields.io/badge/Bedrock-Claude_Sonnet_4-blue)](https://aws.amazon.com/bedrock/)
[![React](https://img.shields.io/badge/React-18.3.1-61DAFB?logo=react)](https://react.dev/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)](https://www.python.org/)

## 📖 개요

재고 확인부터 발주 승인까지 전체 구매 프로세스를 자동화하는 지능형 챗봇 시스템입니다. Amazon Bedrock Claude의 자연어 처리 기능을 활용하여 사용자가 대화형 인터페이스를 통해 재고를 관리하고, 견적을 비교하며, 주문을 생성하고 승인을 처리할 수 있습니다.

### 🎯 주요 기능

- **🔐 엔터프라이즈 인증**: AWS Cognito 통합 (JWT 토큰 및 역할 기반 접근 제어)
- **💬 자연어 인터페이스**: AI와 채팅하여 재고 및 주문 관리
- **🤖 AI 기반 추천**: 가격, 납기, 품질을 고려한 스마트 공급업체 추천
- **📊 역할 기반 대시보드**: 사용자, 팀장, 임원, 관리자별 맞춤형 뷰
- **📈 실시간 활동 로그**: 모든 작업에 대한 완전한 감사 추적
- **⚡ 서버리스 아키텍처**: 확장성을 위한 완전 관리형 AWS 서비스

### ✨ 핵심 기능

| 기능 | 설명 |
|------|------|
| 📦 재고 조회 | 안전 재고 알림이 포함된 실시간 재고 상태 |
| 💰 견적 비교 | AI 기반 공급업체 비교 및 추천 |
| 📝 발주 생성 | 자동 검증이 포함된 원클릭 주문 |
| ✅ 승인 워크플로우 | 주문 금액에 따른 다단계 승인 프로세스 |
| 📋 발주 관리 | 상태 추적이 포함된 완전한 주문 이력 |
| 🔔 재고 부족 알림 | 안전 재고 미만 품목에 대한 자동 알림 |

---

## 🏗️ 아키텍처

### 시스템 아키텍처 다이어그램

![아키텍처 다이어그램](다이어그램/agent.drawio.png)

### 아키텍처 개요

```
┌─────────────┐
│   사용자    │
└──────┬──────┘
       │
       ↓
┌─────────────────────────────────┐
│  CloudFront + S3 (React App)    │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  Amazon Cognito (인증)          │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  API Gateway + Authorizer       │
└────────────┬────────────────────┘
             │
             ↓
┌─────────────────────────────────┐
│  AWS Lambda (Python 3.12)       │
│  ├─ 채팅 핸들러                 │
│  ├─ 재고 확인                   │
│  ├─ 견적 비교                   │
│  ├─ 주문 관리                   │
│  └─ 승인 핸들러                 │
└────────────┬────────────────────┘
             │
      ┌──────┴──────┐
      ↓             ↓
┌──────────┐  ┌──────────────┐
│ DynamoDB │  │ Bedrock      │
│ Tables   │  │ Claude       │
│ (6개)    │  │ Sonnet 4     │
└──────────┘  └──────────────┘
```

---

## 🛠️ 기술 스택

### 프론트엔드
- **React** 18.3.1 - UI 프레임워크
- **AWS Amplify** - Cognito 인증
- **Axios** - HTTP 클라이언트
- **CSS3** - 반응형 디자인

### 백엔드
- **AWS Lambda** - 서버리스 컴퓨팅 (Python 3.12)
- **LangChain** 0.3.14 - AI 오케스트레이션
- **Amazon Bedrock** - NLP용 Claude Sonnet 4
- **Amazon DynamoDB** - NoSQL 데이터베이스 (6개 테이블)

### 인프라
- **Amazon S3** - 정적 웹사이트 호스팅
- **Amazon CloudFront** - CDN
- **Amazon API Gateway** - Cognito Authorizer가 포함된 REST API
- **Amazon Cognito** - 사용자 인증 및 권한 부여

---

## 🚀 시작하기

### 사전 요구사항

- Node.js 18+
- Python 3.12+
- AWS 계정
- AWS CLI 구성 완료

### 환경 설정

1. **저장소 클론**
```bash
git clone https://github.com/jinyanyou/ai-procurement-agent.git
cd ai-procurement-agent
```

2. **프론트엔드 설정**
```bash
cd frontend
npm install
```

3. **AWS 설정 구성**

`frontend/src/aws-config.js` 생성:
```javascript
const awsConfig = {
  Auth: {
    Cognito: {
      userPoolId: 'YOUR_USER_POOL_ID',
      userPoolClientId: 'YOUR_CLIENT_ID',
      loginWith: {
        username: true,
      },
    }
  }
};
export default awsConfig;
```

`frontend/.env` 생성:
```
REACT_APP_API_URL=https://YOUR_API_GATEWAY_URL/prod/chat
```

4. **개발 서버 실행**
```bash
npm start
```

### AWS 배포

자세한 배포 지침은 `docs/개발가이드.md`를 참조하세요.

**필요한 AWS 리소스:**
- 사용자 지정 속성이 포함된 Cognito User Pool
- Cognito Authorizer가 포함된 API Gateway
- Lambda 함수 (8개)
- DynamoDB 테이블 (6개)
- 호스팅용 S3 버킷
- CloudFront 배포

---

## 👥 사용자 역할 및 권한

| 역할 | 권한 |
|------|------|
| 👤 일반 사용자 | 재고 조회, 발주 생성 |
| 👨‍💼 팀장 | + 발주 승인/반려 |
| 🎩 사장 | + 모든 발주 가시성 |
| 👑 관리자 | + 활동 로그, 전체 관리 |

---

## 📸 스크린샷

### 채팅 인터페이스
재고 관리를 위한 자연어 상호작용:
- 재고 상태 확인
- 공급업체 견적 비교
- AI 추천이 포함된 주문 생성

### 관리자 대시보드
- 실시간 주문 관리
- 활동 로그 모니터링
- 승인 워크플로우 추적

### 승인 대시보드
주문 승인 기능이 포함된 팀장 및 임원을 위한 역할 기반 대시보드.

---

## 🔒 보안 기능

- ✅ **JWT 토큰 인증**: Cognito를 사용한 안전한 토큰 기반 인증
- ✅ **비밀번호 해싱**: Cognito를 통한 자동 bcrypt 해싱
- ✅ **API Gateway Authorizer**: API 계층에서의 토큰 검증
- ✅ **역할 기반 접근 제어**: 사용자 역할별 세분화된 권한
- ✅ **세션 관리**: 자동 토큰 갱신
- ✅ **HTTPS**: CloudFront를 통한 모든 통신 암호화

---

## 📊 데이터베이스 스키마

### DynamoDB 테이블

1. **procurement-inventory** - 재고 관리
2. **procurement-suppliers** - 공급업체 정보
3. **procurement-orders** - 주문 기록
4. **procurement-sessions** - 세션 메모리
5. **procurement-activity-logs** - 활동 감사 추적
6. **Cognito User Pool** - 사용자 인증 (users 테이블 대체)

---

## 🎯 주요 구현 세부사항

### AI 통합
- **모델**: Amazon Bedrock Claude Sonnet 4
- **프레임워크**: 오케스트레이션을 위한 LangChain
- **의도 인식**: NLP 기반 사용자 의도 분석
- **컨텍스트 관리**: 세션 기반 대화 메모리

### 인증 흐름
```
1. 사용자 로그인 → Cognito가 자격 증명 검증
2. Cognito가 JWT 토큰(ID Token) 발급
3. 프론트엔드가 토큰을 sessionStorage에 저장
4. API 요청에 Authorization 헤더 포함
5. API Gateway가 Authorizer를 통해 토큰 검증
6. Lambda가 검증된 사용자 클레임 수신
```

### 시간대
모든 타임스탬프는 **KST(한국 표준시, UTC+9)**로 저장 및 표시됩니다.

---

## 📁 프로젝트 구조

```
ai-procurement-agent/
├── frontend/                # React 애플리케이션
│   ├── src/
│   │   ├── App.js          # 탭 관리가 포함된 메인 앱
│   │   ├── Login.js        # Cognito 인증
│   │   ├── ChatBot.js      # 채팅 인터페이스
│   │   ├── AdminDashboard.js
│   │   └── ApprovalDashboard.js
│   └── build/              # 프로덕션 빌드
│
├── backend/
│   ├── lambda/             # Lambda 함수
│   │   ├── chat_handler_direct.py
│   │   └── tools/          # 개별 도구 함수
│   └── dynamodb/           # DynamoDB 스크립트
│
├── 다이어그램/              # 아키텍처 다이어그램
├── docs/                   # 문서
│   ├── *.md               # 주요 문서
│   ├── presentation/      # 발표 자료
│   └── archived/          # 보관 문서
└── README.md              # 프로젝트 문서 (영문)
```

---

## 📝 문서

- **README_KR.md** (이 파일) - 한국어 프로젝트 문서
- **README.md** - 영문 프로젝트 문서
- **docs/PROJECT_DOCUMENTATION.md** - 완전한 시스템 문서
- **docs/COGNITO_SETUP.md** - Cognito 통합 가이드
- **docs/개발가이드.md** - 개발 가이드 (한국어)
- **docs/실행가이드.md** - 실행 가이드 (한국어)

자세한 문서 목록은 [docs/README.md](docs/README.md)를 참조하세요.

---

## 🔮 향후 개선사항

### 우선순위 높음
- [ ] Refresh Token을 사용한 자동 토큰 갱신
- [ ] 비밀번호 재설정 기능
- [ ] 이메일/SMS 알림
- [ ] 주문 취소 기능

### 우선순위 중간
- [ ] Cognito User Groups
- [ ] 관리자 사용자 관리 UI
- [ ] 대시보드 차트 및 분석
- [ ] Excel 내보내기

### 우선순위 낮음
- [ ] 다단계 인증(MFA)
- [ ] 소셜 로그인 (Google, Microsoft)
- [ ] 음성 인터페이스
- [ ] 모바일 앱

---

## 📊 프로젝트 통계

- **개발 기간**: 2일
- **Lambda 함수**: 8개
- **DynamoDB 테이블**: 6개
- **구현된 기능**: 12개 이상
- **코드 라인 수**: ~5,000줄 이상

---

## ⚠️ 중요 사항

### AWS 리소스 관리
- 이 프로젝트는 비용이 발생할 수 있는 AWS 서비스를 사용합니다
- AWS 리소스가 삭제되면 데모 배포 URL이 비활성화될 수 있습니다
- 코드의 Cognito User Pool ID 및 API Gateway 엔드포인트는 참고용입니다

### 보안 고려사항
- AWS 자격 증명이나 비밀 정보를 Git에 커밋하지 마세요
- Cognito 앱 클라이언트 비밀을 정기적으로 교체하세요
- 최소 권한 액세스를 위한 IAM 정책 검토
- 모니터링을 위한 CloudWatch 로깅 활성화

---

## 🤝 기여

기여를 환영합니다! Pull Request를 자유롭게 제출해주세요.

---

## 📄 라이선스

이 프로젝트는 교육 및 시연 목적입니다.

---

## 👤 작성자

**7팀** - AWS AI/ML 프로젝트

---

## 🙏 감사의 말

- AI 기능을 제공하는 Amazon Bedrock 및 Claude
- 인프라를 제공하는 AWS 서버리스 서비스
- AI 오케스트레이션 프레임워크를 제공하는 LangChain

---

## 📧 문의

질문이나 피드백이 있으시면 GitHub에 이슈를 생성해주세요.

---

**⚡ AWS Bedrock Claude Sonnet 4와 ❤️로 제작되었습니다**
