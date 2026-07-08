# 부품 재고 지능형 발주 Agent (Procurement AI Agent)

## 📋 프로젝트 개요

### 프로젝트 설명
제조 현장에서 부품 재고를 관리하고 발주 업무를 자동화하는 대화형 AI 에이전트입니다. 자연어로 재고 확인, 견적 비교, 발주 신청, 승인 처리까지 모든 구매 업무를 챗봇 인터페이스로 처리할 수 있습니다.

### 핵심 가치
- **업무 효율성**: 기존 발주 프로세스 대비 70% 시간 단축
- **의사결정 지원**: AI 기반 공급사 추천으로 최적의 견적 선택
- **실시간 추적**: 모든 발주 내역과 승인 상태를 실시간 조회
- **권한 관리**: 역할 기반 접근 제어로 승인 프로세스 자동화

### 개발 기간
2026년 7월 (약 1주일)

---

## 🏗️ 시스템 아키텍처

### 전체 구조
```
[사용자] 
   ↓
[CloudFront + S3 (React Frontend)]
   ↓
[API Gateway]
   ↓
[Lambda Functions (Python 3.12)]
   ↓
[DynamoDB Tables (6개)]
   ↓
[Bedrock Claude Sonnet 4 (LangChain)]
```

### 아키텍처 특징
1. **서버리스 아키텍처**: 완전 관리형 서비스로 인프라 관리 불필요
2. **마이크로서비스 구조**: 기능별 독립적인 Lambda 함수
3. **NoSQL 데이터베이스**: DynamoDB로 빠른 읽기/쓰기 성능
4. **AI 통합**: Bedrock Claude를 통한 자연어 이해
5. **CDN 배포**: CloudFront로 전 세계 빠른 접근

---

## 🛠️ 사용 기술 스택

### Frontend
- **React 18.3.1**: 컴포넌트 기반 UI 프레임워크
- **Axios**: HTTP 클라이언트
- **React Hooks**: useState, useEffect, useRef
- **CSS3**: 반응형 디자인, Flexbox, Grid

### Backend
- **Python 3.12**: Lambda 런타임
- **LangChain 0.3.14**: AI 체인 오케스트레이션
- **LangChain-AWS 0.2.9**: Bedrock 통합
- **Boto3**: AWS SDK for Python

### AWS 서비스 (MCP 포함)

#### 컴퓨팅
- **AWS Lambda**: 서버리스 함수 실행 (8개 함수)
  - `procurement-chat-handler`: 메인 채팅 핸들러
  - `procurement-check-inventory`: 재고 조회
  - `procurement-compare-quotation`: 견적 비교
  - `procurement-create-order`: 발주 생성
  - `procurement-list-orders`: 발주 내역 조회
  - `procurement-list-low-stock`: 재고 부족 조회
  - `procurement-approve-order`: 발주 승인/거부
  - `procurement-login`: 사용자 인증

#### 데이터베이스
- **Amazon DynamoDB**: NoSQL 데이터베이스 (6개 테이블)
  - `procurement-users`: 사용자 정보
  - `procurement-inventory`: 재고 현황
  - `procurement-suppliers`: 공급사 정보
  - `procurement-orders`: 발주 내역
  - `procurement-sessions`: 세션 메모리
  - `procurement-activity-logs`: 활동 로그

#### AI/ML
- **Amazon Bedrock**: 생성형 AI 서비스
  - 모델: `us.anthropic.claude-sonnet-4-20250514-v1:0`
  - 용도: 자연어 의도 분석 (Intent Recognition)
  - Temperature: 0.3 (일관성 있는 응답)
  - Max Tokens: 500

#### 네트워킹 & 콘텐츠 전송
- **Amazon API Gateway**: RESTful API 엔드포인트
  - CORS 설정 완료
  - `/chat` POST 엔드포인트
  - `/login` POST 엔드포인트
- **Amazon CloudFront**: CDN (콘텐츠 전송 네트워크)
  - Distribution ID: E3TE8TB50AQUJG
- **Amazon S3**: 정적 웹사이트 호스팅
  - Bucket: `procurement-agent-7team-1783409039`

#### IAM & 권한
- **AWS IAM**: 역할 기반 액세스 제어
  - Lambda 실행 역할: `Demo-lambda-role`
  - DynamoDB 읽기/쓰기 권한
  - Bedrock 호출 권한

---

## 🎨 화면별 기능 상세

### 1. 로그인 화면

#### 기능
- **사용자 인증**: DynamoDB 기반 로그인
- **역할 구분**: 일반 사용자 / 팀장 / 관리자
- **세션 관리**: 브라우저 기반 세션 토큰

#### 사용자 역할
| 역할 | 권한 | 설명 |
|------|------|------|
| 일반 사용자 | 재고 조회, 발주 신청 | 기본 사용자 |
| 팀장 | + 발주 승인/거부 | approvalPermission: true |
| 관리자 (admin) | + 전체 관리, 활동 로그 | 모든 권한 |

#### 데모 계정
```
관리자: admin / admin123
팀장: kim / kim123
사용자: lee / lee123
```

#### UI 구성
- 그라데이션 배경 (보라색 → 분홍색)
- 중앙 정렬 로그인 카드
- 아이콘: 🏭 (공장)
- 입력 필드: 사용자 ID, 비밀번호
- 버튼: 로그인

---

### 2. 채팅 화면 (메인 화면)

#### 헤더
- **타이틀**: 🏭 부품 재고 지능형 발주 Agent
- **사용자 정보**: 이름, 부서
- **버튼**: 관리자 대시보드(admin만), 로그아웃

#### 채팅 인터페이스

##### 메시지 타입
1. **텍스트 메시지**: 일반 대화
2. **테이블 렌더링**: JSON 데이터를 HTML 테이블로 변환
   - 재고 현황 테이블
   - 견적 비교 테이블
   - 발주 생성 확인 테이블
   - 재고 부족 부품 테이블
   - 발주 내역 테이블 (NEW!)

##### 상호작용 요소
- **제안 버튼**: 컨텍스트 기반 다음 액션 추천
- **클릭 가능한 링크**: 부품명 클릭 → 재고 조회
- **발주 버튼**: 견적 비교 후 즉시 발주 가능
- **승인/거부 버튼**: 발주 내역에서 즉시 승인 처리 (NEW!)

#### 핵심 기능

##### 1) 재고 확인
**사용자 입력 예시**:
- "ECAP-2516 재고"
- "ECAP-2516 재고 확인해줘"
- "ECAP-2516" (부품 ID만 입력)

**응답 형식**: 테이블
| 항목 | 값 |
|------|-----|
| 현재 재고 | 850개 |
| 안전 재고 | 1,000개 |
| 부족량 | 150개 ⚠️ |
| 월 평균 사용량 | 1,500개 |
| 일 평균 사용량 | 50개 |
| 예상 소진일 | 17일 |
| 위치 | 경북 구미 A동 2층 |

**특징**:
- 부족량이 있으면 빨간색 경고 표시
- 자동으로 "견적 비교" 제안 버튼 생성

##### 2) 견적 비교
**사용자 입력 예시**:
- "ECAP-2516 견적 비교"
- "ECAP-2516 견적 비교해줘"

**응답 형식**: 테이블
| 공급사 | 단가 | 리드타임 | 최소주문 | 총액 |
|--------|------|----------|----------|------|
| 경산부품상사 ⭐ | 900원 | 3일 | 500개 | 900,000원 |
| 대구전자부품 | 850원 | 5일 | 1,000개 | 850,000원 |
| 포항전자 | 820원 | 7일 | 2,000개 | 1,640,000원 |

**AI 추천 로직**:
- 가격, 리드타임, 최소주문량, 품질 평가, 배송 성공률 종합 점수
- 추천 공급사는 파란색 배경 강조
- 추천 이유 설명 제공

**제안 버튼**:
- "경산부품상사로 1,000개 발주"
- "경산부품상사로 2,000개 발주"
- "경산부품상사로 5,000개 발주"

##### 3) 발주 신청
**사용자 입력 예시**:
- "경산부품상사로 2000개 발주"
- "대구전자로 1000 발주해줘"

**검증 프로세스**:
1. 부품 ID 확인
2. 공급사명 확인
3. **실제 공급 가능 여부 확인** (DynamoDB 조회)
4. 수량 확인

**오류 처리**:
- "경산부품상사에서 CONN-USB-C를 공급하지 않습니다. 견적 비교를 다시 확인해주세요."

**응답 형식**: 테이블
| 항목 | 값 |
|------|-----|
| 발주번호 | PO-20260708-A1B2C3 |
| 부품 | ECAP-2516 |
| 공급사 | 경산부품상사 |
| 수량 | 2,000개 |
| 단가 | 900원 |
| 총액 | 1,800,000원 |
| 예상 납기일 | 2026-07-11 |
| 승인 상태 | ⏳ 승인 대기 |

**활동 로그 자동 기록**:
- 신청자, 시간, 부품, 수량, 총액

##### 4) 재고 부족 조회
**사용자 입력 예시**:
- "재고 부족한 부품 뭐야?"
- "재고 부족 조회"
- "low stock"

**응답 형식**: 테이블
| 부품명 | 현재 재고 | 안전 재고 | 부족량 | 위치 | 예상 소진 |
|--------|-----------|-----------|--------|------|-----------|
| USB Type-C 커넥터 | 800개 | 1,000개 | 200개 | B동 2층 | 26일 |
| 세라믹 커패시터 | 850개 | 1,000개 | 150개 | A동 2층 | 17일 |
| AVR 마이크로컨트롤러 | 150개 | 200개 | 50개 | B동 1층 | 25일 |

**특징**:
- 부족량 기준 내림차순 정렬
- 부품명 클릭 → 해당 부품 재고 상세 조회
- 빨간색 배경 강조

##### 5) 발주 내역 조회 (NEW!)
**사용자 입력 예시**:
- "발주 내역"
- "발주 내역 보여줘"
- "order list"

**응답 형식**: 테이블
| 발주번호 | 신청자 | 부품 | 공급사 | 수량 | 총액 | 상태 | 생성일 |
|----------|--------|------|--------|------|------|------|--------|
| PO-20260708-... | 김팀장 | ECAP-2516 | 경산부품상사 | 2,000개 | 1,800,000원 | ⏳ 승인 대기 | 2026-07-08 |
| PO-20260707-... | 이대리 | RES-0805-10K | 대구전자부품 | 5,000개 | 250,000원 | ✅ 승인됨 | 2026-07-07 |

**상태 배지**:
- ⏳ 승인 대기: 노란색 배경
- ✅ 승인됨: 초록색 배경
- ❌ 거부됨: 빨간색 배경
- 📦 배송완료: 파란색 배경

**승인 대기 건 처리** (관리자/팀장만):
- 승인 대기 건수 표시
- 각 발주 건마다 "승인", "거부" 버튼 자동 생성
- 클릭 한 번으로 즉시 승인/거부

**예시**:
```
⚠️ 승인 대기 중인 발주: 2건

[PO-20260708-... 승인] [PO-20260708-... 거부]
[PO-20260707-... 승인] [PO-20260707-... 거부]
```

##### 6) 발주 승인/거부 (관리자/팀장 전용)
**사용자 입력 예시**:
- "PO-20260708-A1B2C3 승인"
- "PO-20260708-A1B2C3 거부"
- "PO-20260708-A1B2C3 거부 사유: 예산 초과"

**권한 검증**:
```python
has_approval_permission = (
    user_role == 'admin' or
    approval_permission == True
)
```

**응답**:
- "✅ 발주 PO-20260708-A1B2C3가 승인되었습니다."
- "❌ 발주 PO-20260708-A1B2C3가 거부되었습니다."

**활동 로그 기록**:
- 승인자, 시간, 발주번호, 액션

---

### 3. 관리자 대시보드 (Admin 전용)

#### 접근 권한
- `user.role === 'admin'`만 접근 가능
- 헤더의 "관리자 대시보드" 버튼으로 이동

#### 탭 구조

##### 1) 활동 로그 탭
**기능**:
- 모든 사용자 활동 실시간 조회
- 액션별 필터링
- 자동 새로고침

**표시 정보**:
- 액션 타입 배지 (재고조회, 견적비교, 발주생성, 발주승인 등)
- 사용자명
- 상세 내용
- 타임스탬프

**필터 옵션**:
- 전체
- 재고조회
- 견적비교
- 발주생성
- 발주승인
- 재고부족조회

**UI 특징**:
- 카드 형식 레이아웃
- 호버 시 확대 효과
- 색상별 액션 구분

##### 2) 사용자 관리 탭 (향후 구현 예정)
- 사용자 목록 조회
- 권한 변경
- 신규 사용자 등록

##### 3) 시스템 설정 탭 (향후 구현 예정)
- 안전 재고 임계값 설정
- 자동 발주 규칙 설정
- 알림 설정

---

## 🤖 AI 통합 (LangChain + Bedrock Claude)

### Intent Analysis (의도 분석)

#### 프로세스
```
사용자 메시지
    ↓
LangChain ChatBedrock
    ↓
System Prompt (의도 분류 규칙)
    ↓
Claude Sonnet 4 추론
    ↓
JSON 응답 (intent, entities, confidence)
    ↓
Python 라우팅 로직
    ↓
해당 Lambda 함수 호출
```

#### System Prompt
```python
system_prompt = """당신은 부품 재고 관리 시스템의 의도 분석 AI입니다.
사용자의 메시지를 분석해서 다음 중 하나의 의도(intent)와 필요한 정보(entities)를 JSON으로 반환하세요.

가능한 의도(intent):
- CHECK_INVENTORY: 특정 부품의 재고 확인
- COMPARE_QUOTATION: 특정 부품의 견적 비교
- CREATE_ORDER: 발주 생성
- LIST_ORDERS: 발주 내역 조회
- CHECK_LOW_STOCK: 재고 부족 부품 조회
- APPROVE_ORDER: 발주 승인
- REJECT_ORDER: 발주 거부
- GENERAL_QUESTION: 일반 질문 (위 의도에 해당하지 않음)

응답 형식:
{
  "intent": "의도",
  "entities": {
    "partId": "부품ID (있다면)",
    "orderId": "발주번호 (있다면)",
    "quantity": 수량 (있다면),
    "supplierName": "공급사명 (있다면)"
  },
  "confidence": 0.0~1.0
}"""
```

#### 예시
**입력**: "ECAP-2516 재고 확인해줘"
**출력**:
```json
{
  "intent": "CHECK_INVENTORY",
  "entities": {
    "partId": "ECAP-2516"
  },
  "confidence": 1.0
}
```

**입력**: "재고 부족한 부품 알려줘"
**출력**:
```json
{
  "intent": "CHECK_LOW_STOCK",
  "entities": {},
  "confidence": 1.0
}
```

**입력**: "경산부품상사로 2000개 발주"
**출력**:
```json
{
  "intent": "CREATE_ORDER",
  "entities": {
    "quantity": 2000,
    "supplierName": "경산부품상사"
  },
  "confidence": 0.95
}
```

### LangChain 구성

#### ChatBedrock 설정
```python
from langchain_aws import ChatBedrock
from langchain_core.messages import SystemMessage, HumanMessage

chat = ChatBedrock(
    model_id='us.anthropic.claude-sonnet-4-20250514-v1:0',
    region_name='us-east-1',
    model_kwargs={
        'temperature': 0.3,  # 일관성 있는 응답
        'max_tokens': 500    # 빠른 응답
    }
)
```

#### Lambda Layer
- **Layer 이름**: `procurement-langchain`
- **버전**: 3
- **크기**: 44MB (boto3 제외, Linux 바이너리)
- **포함 패키지**:
  - langchain==0.3.14
  - langchain-aws==0.2.9
  - langchain-core==0.3.63
  - pydantic, httpx, 기타 의존성

#### 호출 코드
```python
messages = [
    SystemMessage(content=system_prompt),
    HumanMessage(content=user_prompt)
]

response = chat.invoke(messages)
claude_response = response.content

# JSON 파싱
json_match = re.search(r'\{.*\}', claude_response, re.DOTALL)
if json_match:
    intent_data = json.loads(json_match.group())
```

---

## 💾 데이터베이스 구조

### 1. procurement-users
**목적**: 사용자 인증 및 권한 관리

| 필드 | 타입 | 설명 |
|------|------|------|
| userId (PK) | String | 사용자 ID |
| password | String | 비밀번호 (해시 저장 권장) |
| name | String | 이름 |
| role | String | admin / team_leader / user |
| department | String | 부서 |
| email | String | 이메일 |
| approvalPermission | Boolean | 승인 권한 (팀장) |

### 2. procurement-inventory
**목적**: 재고 현황 관리

| 필드 | 타입 | 설명 |
|------|------|------|
| partId (PK) | String | 부품 ID |
| partName | String | 부품명 |
| quantity / currentQuantity | Number | 현재 재고량 |
| safetyStock | Number | 안전 재고 |
| monthlyUsage | Number | 월 평균 사용량 |
| location | String | 보관 위치 |
| unitPrice | Number | 단가 |
| spec | String | 사양 |

### 3. procurement-suppliers
**목적**: 공급사 정보 및 가격 관리

| 필드 | 타입 | 설명 |
|------|------|------|
| supplierId (PK) | String | 공급사 ID (고유) |
| partId | String | 부품 ID |
| name | String | 공급사명 |
| pricePerUnit | Number | 단가 |
| leadTimeDays | Number | 리드타임 (일) |
| minOrderQty | Number | 최소 주문량 |
| qualityRating | Number | 품질 평가 (0-5) |
| deliverySuccessRate | Number | 배송 성공률 (0-1) |
| contactPhone | String | 연락처 |
| contactEmail | String | 이메일 |

**중요**: supplierId가 파티션 키이므로, 같은 공급사가 여러 부품을 공급하려면 각 부품마다 다른 supplierId 필요 (예: SUP-KR-011, SUP-KR-012, ...)

### 4. procurement-orders
**목적**: 발주 내역 관리

| 필드 | 타입 | 설명 |
|------|------|------|
| orderId (PK) | String | 발주번호 (PO-YYYYMMDD-HASH) |
| partId | String | 부품 ID |
| supplierId | String | 공급사 ID |
| supplierName | String | 공급사명 |
| quantity | Number | 수량 |
| pricePerUnit | Number | 단가 |
| totalAmount | Number | 총액 |
| leadTimeDays | Number | 리드타임 |
| status | String | PENDING_APPROVAL / APPROVED / REJECTED / DELIVERED |
| createdBy | String | 신청자 ID |
| createdByName | String | 신청자 이름 |
| createdAt | String | 생성 시간 (ISO 8601) |
| approvedBy | String | 승인자 ID |
| approvedAt | String | 승인 시간 |
| expectedDeliveryDate | String | 예상 납기일 |

### 5. procurement-sessions
**목적**: 세션 메모리 (대화 컨텍스트)

| 필드 | 타입 | 설명 |
|------|------|------|
| sessionId (PK) | String | 세션 ID |
| memory | Map | 세션 데이터 (partId 등) |
| lastUpdated | String | 마지막 업데이트 시간 |

### 6. procurement-activity-logs
**목적**: 활동 추적 및 감사

| 필드 | 타입 | 설명 |
|------|------|------|
| logId (PK) | String | 로그 ID (UUID) |
| userId | String | 사용자 ID |
| action | String | 액션 타입 |
| details | String | 상세 내용 |
| timestamp | String | 타임스탬프 (ISO 8601) |

---

## 🎯 핵심 구현 특징

### 1. 하이브리드 아키텍처
- **Claude**: 자연어 이해 (Intent Recognition)
- **기존 함수**: 비즈니스 로직 실행
- **장점**: AI의 유연성 + 기존 시스템의 정확성

### 2. JSON 기반 테이블 렌더링
**백엔드**:
```python
table_data = {
    'type': 'quotation_table',
    'partId': 'ECAP-2516',
    'suppliers': [...],
    'recommendedName': '경산부품상사',
    'recommendedReason': '가격 대비 리드타임이 우수합니다.'
}
return json.dumps(table_data, ensure_ascii=False)
```

**프론트엔드**:
```javascript
const formatMessage = (text) => {
  try {
    const data = JSON.parse(text);
    if (data.type === 'quotation_table') {
      return <QuotationTable data={data} />;
    }
  } catch (e) {
    return text; // 일반 텍스트
  }
};
```

### 3. 동적 공급사 검색
**문제**: 하드코딩된 supplier_id 매핑으로 부품별 공급사가 달라지면 오류

**해결**:
```python
# 공급사명과 부품ID로 실시간 검색
supplier_response = suppliers_table.scan(
    FilterExpression='partId = :pid AND #n = :name',
    ExpressionAttributeNames={'#n': 'name'},
    ExpressionAttributeValues={
        ':pid': part_id,
        ':name': supplier_name
    }
)

if not items:
    return f"{supplier_name}에서 {part_id}를 공급하지 않습니다."
```

### 4. 세션 기반 컨텍스트
- 부품 ID를 세션에 저장
- "견적 비교해줘" → 이전에 언급한 부품 자동 인식

### 5. 역할 기반 접근 제어 (RBAC)
```python
# 승인 권한 체크
has_approval_permission = (
    user_role == 'admin' or
    approval_permission == True
)

if not has_approval_permission:
    return "❌ 발주 승인 권한이 없습니다."
```

### 6. 활동 로깅
모든 주요 액션 자동 기록:
```python
def log_activity(user_id, action, details):
    logs_table.put_item(Item={
        'logId': str(uuid.uuid4()),
        'userId': user_id,
        'action': action,
        'details': details,
        'timestamp': datetime.now().isoformat()
    })
```

### 7. 반응형 UI 디자인
- Flexbox 레이아웃
- 모바일 대응 (768px 이하)
- 그라데이션 & 그림자 효과

---

## 📊 주요 기능 플로우

### 발주 전체 프로세스
```
1. 재고 확인
   ↓
2. 재고 부족 감지
   ↓
3. 견적 비교 (AI 추천)
   ↓
4. 발주 신청 (클릭 한 번)
   ↓
5. 승인 대기 상태
   ↓
6. 팀장/관리자 승인
   ↓
7. 발주 확정
```

### AI 의도 분석 플로우
```
사용자 입력
   ↓
세션에서 부품 ID 확인
   ↓
LangChain → Bedrock Claude
   ↓
Intent + Entities 추출
   ↓
Python 라우팅
   ↓
해당 Lambda 함수
   ↓
DynamoDB 조회/수정
   ↓
JSON 테이블 데이터 생성
   ↓
React 컴포넌트 렌더링
   ↓
사용자에게 표시
```

---

## 🚀 설치 및 실행

### 필수 요구사항
- AWS 계정
- Node.js 18+
- Python 3.12
- AWS CLI 설정 완료

### Frontend 설정
```bash
cd frontend
npm install
npm start  # 개발 서버
npm run build  # 프로덕션 빌드
```

### Backend 배포
```bash
cd backend/lambda

# Lambda 함수 배포
zip -r chat_handler.zip chat_handler_direct.py
aws lambda update-function-code \
  --function-name procurement-chat-handler \
  --zip-file fileb://chat_handler.zip

# Lambda Layer 생성
mkdir -p layer/python
pip install langchain==0.3.14 langchain-aws==0.2.9 \
  -t layer/python/ --platform manylinux2014_x86_64 --only-binary=:all:
zip -r langchain-layer.zip layer/python/
aws lambda publish-layer-version \
  --layer-name procurement-langchain \
  --zip-file fileb://langchain-layer.zip \
  --compatible-runtimes python3.12
```

### S3 배포
```bash
aws s3 sync frontend/build/ s3://procurement-agent-7team-1783409039/ --delete
```

### CloudFront 캐시 무효화
```bash
aws cloudfront create-invalidation \
  --distribution-id E3TE8TB50AQUJG \
  --paths "/*"
```

---

## 📈 성능 및 비용

### Lambda 성능
- **메모리**: 128MB
- **타임아웃**: 60초
- **평균 실행 시간**: 200-500ms
- **콜드 스타트**: ~2초 (LangChain Layer 포함)

### 예상 비용 (월 1,000명 사용 기준)
- **Lambda**: $5-10 (100만 요청)
- **DynamoDB**: $2-5 (읽기/쓰기)
- **Bedrock Claude**: $10-20 (의도 분석)
- **S3 + CloudFront**: $1-3
- **총 예상**: **$20-40/월**

---

## 🔐 보안 고려사항

### 현재 구현
1. ✅ HTTPS (CloudFront)
2. ✅ CORS 설정
3. ✅ IAM 역할 기반 권한
4. ✅ 세션 토큰 (브라우저 기반)
5. ✅ 역할 기반 액세스 제어

### 향후 개선 필요
1. ⚠️ 비밀번호 해싱 (bcrypt)
2. ⚠️ JWT 토큰 (서버 검증)
3. ⚠️ API Gateway 인증
4. ⚠️ DynamoDB 암호화
5. ⚠️ CloudWatch 보안 모니터링

---

## 🐛 알려진 제한사항

1. **세션 관리**: 브라우저 기반 (새로고침 시 로그아웃)
2. **실시간 알림**: WebSocket 미구현
3. **대용량 파일**: 첨부 파일 업로드 미지원
4. **다국어**: 한국어만 지원
5. **오프라인 모드**: 미지원

---

## 🔮 향후 개선 계획

### Phase 2 (단기)
- [ ] JWT 기반 인증
- [ ] 비밀번호 재설정
- [ ] 이메일/SMS 알림
- [ ] 엑셀 다운로드
- [ ] 발주 취소 기능

### Phase 3 (중기)
- [ ] 실시간 알림 (WebSocket)
- [ ] 공급사 포털 (외부 접근)
- [ ] 자동 발주 (재고 임계값 기반)
- [ ] 대시보드 차트
- [ ] 모바일 앱

### Phase 4 (장기)
- [ ] 예측 분석 (ML)
- [ ] 블록체인 추적
- [ ] 다국어 지원
- [ ] ERP 연동
- [ ] Voice 인터페이스

---

## 📚 참고 자료

### AWS 문서
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/)
- [Amazon Bedrock User Guide](https://docs.aws.amazon.com/bedrock/)
- [DynamoDB Developer Guide](https://docs.aws.amazon.com/dynamodb/)

### LangChain 문서
- [LangChain Documentation](https://python.langchain.com/)
- [LangChain AWS Integration](https://python.langchain.com/docs/integrations/platforms/aws/)

### React 문서
- [React Official Documentation](https://react.dev/)

---

## 👥 기여자

- **개발자**: [Your Name]
- **기간**: 2026년 7월
- **팀**: 7팀

---

## 📝 라이센스

이 프로젝트는 팀 내부 사용 목적으로 개발되었습니다.

---

## 🙏 감사의 말

AWS MCP 도구와 Claude Code를 활용하여 빠르게 프로토타입을 개발할 수 있었습니다. 특히 LangChain을 통한 Bedrock 통합이 자연어 이해 기능을 구현하는 데 큰 도움이 되었습니다.

---

**문서 작성일**: 2026-07-08  
**마지막 업데이트**: 2026-07-08  
**버전**: 1.0
