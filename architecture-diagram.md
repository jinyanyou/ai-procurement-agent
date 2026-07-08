# 부품 재고 지능형 발주 Agent - 시스템 아키텍처 다이어그램

## 1. Mermaid 다이어그램 (Draw.io에서 Import 가능)

### 전체 시스템 아키텍처

```mermaid
flowchart TB
    subgraph Client["클라이언트"]
        Browser["웹 브라우저<br/>(React App)"]
    end

    subgraph AWS_CDN["AWS CDN & Storage"]
        CloudFront["CloudFront<br/>CDN Distribution"]
        S3["S3 Bucket<br/>procurement-agent-7team"]
    end

    subgraph AWS_API["AWS API Layer"]
        APIGateway["API Gateway<br/>/prod/chat<br/>/prod/login"]
    end

    subgraph AWS_Compute["AWS Lambda Functions"]
        ChatHandler["Lambda: chat-handler<br/>메인 채팅 처리"]
        CheckInventory["Lambda: check-inventory<br/>재고 조회"]
        CompareQuotation["Lambda: compare-quotation<br/>견적 비교"]
        CreateOrder["Lambda: create-order<br/>발주 생성"]
        ListOrders["Lambda: list-orders<br/>발주 내역"]
        LowStock["Lambda: list-low-stock<br/>재고 부족 조회"]
        ApproveOrder["Lambda: approve-order<br/>발주 승인"]
        Login["Lambda: login<br/>사용자 인증"]
    end

    subgraph AWS_AI["AWS AI/ML"]
        Bedrock["Amazon Bedrock<br/>Claude Sonnet 4<br/>LangChain"]
    end

    subgraph AWS_Data["AWS Data Layer"]
        DynamoDB["DynamoDB Tables"]
        Users["procurement-users<br/>사용자"]
        Inventory["procurement-inventory<br/>재고"]
        Suppliers["procurement-suppliers<br/>공급사"]
        Orders["procurement-orders<br/>발주"]
        Sessions["procurement-sessions<br/>세션"]
        Logs["procurement-activity-logs<br/>로그"]
    end

    Browser -->|HTTPS| CloudFront
    CloudFront -->|정적 파일| S3
    Browser -->|API 호출| APIGateway
    APIGateway --> ChatHandler
    APIGateway --> Login

    ChatHandler -->|의도 분석| Bedrock
    ChatHandler --> CheckInventory
    ChatHandler --> CompareQuotation
    ChatHandler --> CreateOrder
    ChatHandler --> ListOrders
    ChatHandler --> LowStock
    ChatHandler --> ApproveOrder

    CheckInventory --> Inventory
    CompareQuotation --> Suppliers
    CreateOrder --> Orders
    CreateOrder --> Logs
    ListOrders --> Orders
    LowStock --> Inventory
    ApproveOrder --> Orders
    ApproveOrder --> Logs
    Login --> Users
    ChatHandler --> Sessions

    style Browser fill:#e1f5ff
    style CloudFront fill:#ff9900
    style S3 fill:#ff9900
    style APIGateway fill:#ff4444
    style ChatHandler fill:#00a1c9
    style Bedrock fill:#8b5cf6
    style DynamoDB fill:#4053d6
```

### 사용자 플로우 - 발주 프로세스

```mermaid
sequenceDiagram
    actor User as 사용자
    participant UI as React UI
    participant API as API Gateway
    participant Chat as Chat Handler
    participant AI as Bedrock Claude
    participant Inv as Inventory Lambda
    participant Quo as Quotation Lambda
    participant Ord as Order Lambda
    participant DB as DynamoDB

    User->>UI: "ECAP-2516 재고"
    UI->>API: POST /chat
    API->>Chat: 메시지 전달
    Chat->>AI: 의도 분석 요청
    AI-->>Chat: CHECK_INVENTORY
    Chat->>Inv: 재고 조회
    Inv->>DB: Scan inventory
    DB-->>Inv: 재고 데이터
    Inv-->>Chat: JSON 테이블
    Chat-->>API: 응답
    API-->>UI: 재고 현황 테이블
    UI-->>User: 부족량 150개 표시

    User->>UI: "견적 비교"
    UI->>API: POST /chat
    API->>Chat: 메시지 전달
    Chat->>AI: 의도 분석
    AI-->>Chat: COMPARE_QUOTATION
    Chat->>Quo: 견적 비교
    Quo->>DB: Scan suppliers
    DB-->>Quo: 공급사 데이터
    Quo-->>Chat: 추천 + 테이블
    Chat-->>API: 응답
    API-->>UI: 견적 비교 테이블
    UI-->>User: 3개 공급사 + 추천

    User->>UI: "경산부품상사 2000개 발주"
    UI->>API: POST /chat
    API->>Chat: 메시지 전달
    Chat->>AI: 의도 분석
    AI-->>Chat: CREATE_ORDER
    Chat->>Ord: 발주 생성
    Ord->>DB: Put order (PENDING)
    Ord->>DB: Put activity log
    DB-->>Ord: 성공
    Ord-->>Chat: 발주번호
    Chat-->>API: 응답
    API-->>UI: 발주 완료 테이블
    UI-->>User: 발주 PO-xxx 생성됨
```

### 데이터베이스 구조

```mermaid
erDiagram
    USERS ||--o{ ORDERS : creates
    USERS ||--o{ ACTIVITY_LOGS : generates
    INVENTORY ||--o{ ORDERS : "ordered for"
    SUPPLIERS ||--o{ ORDERS : supplies
    
    USERS {
        string userId PK
        string password
        string name
        string role
        string department
        boolean approvalPermission
    }
    
    INVENTORY {
        string partId PK
        string partName
        number quantity
        number safetyStock
        number monthlyUsage
        string location
    }
    
    SUPPLIERS {
        string supplierId PK
        string partId
        string name
        number pricePerUnit
        number leadTimeDays
        number minOrderQty
    }
    
    ORDERS {
        string orderId PK
        string partId
        string supplierId
        number quantity
        number totalAmount
        string status
        string createdBy
        string createdAt
    }
    
    SESSIONS {
        string sessionId PK
        map memory
        string lastUpdated
    }
    
    ACTIVITY_LOGS {
        string logId PK
        string userId
        string action
        string details
        string timestamp
    }
```

---

## 2. Draw.io에서 직접 그리기 가이드

### 방법 1: Mermaid Import (추천)

1. **Draw.io 열기** (https://app.diagrams.net/)
2. **Arrange → Insert → Advanced → Mermaid**
3. 위의 Mermaid 코드 복사 & 붙여넣기
4. **Insert** 클릭
5. 자동으로 다이어그램 생성됨!

### 방법 2: 수동으로 그리기

#### 레이어 1: 클라이언트
```
┌─────────────────┐
│  웹 브라우저     │
│  (React App)    │
└─────────────────┘
```

#### 레이어 2: CDN & Storage
```
┌─────────────────┐    ┌─────────────────┐
│   CloudFront    │───→│   S3 Bucket     │
│   (CDN)         │    │  정적 파일      │
└─────────────────┘    └─────────────────┘
```

#### 레이어 3: API Gateway
```
┌──────────────────────────────┐
│      API Gateway             │
│  /prod/chat                  │
│  /prod/login                 │
└──────────────────────────────┘
```

#### 레이어 4: Lambda Functions (8개)
```
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ chat-handler  │  │check-inventory│  │compare-quote  │
└───────────────┘  └───────────────┘  └───────────────┘

┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ create-order  │  │  list-orders  │  │  low-stock    │
└───────────────┘  └───────────────┘  └───────────────┘

┌───────────────┐  ┌───────────────┐
│approve-order  │  │     login     │
└───────────────┘  └───────────────┘
```

#### 레이어 5: AI/ML
```
┌──────────────────────────────┐
│    Amazon Bedrock            │
│  Claude Sonnet 4 (LangChain) │
│  자연어 의도 분석            │
└──────────────────────────────┘
```

#### 레이어 6: DynamoDB (6개 테이블)
```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│    users     │  │  inventory   │  │  suppliers   │
└──────────────┘  └──────────────┘  └──────────────┘

┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│    orders    │  │   sessions   │  │activity-logs │
└──────────────┘  └──────────────┘  └──────────────┘
```

#### 화살표 연결:
1. 웹 브라우저 → CloudFront (HTTPS)
2. CloudFront → S3 (정적 파일)
3. 웹 브라우저 → API Gateway (API 호출)
4. API Gateway → chat-handler & login
5. chat-handler → Bedrock (의도 분석)
6. chat-handler → 다른 Lambda들 (라우팅)
7. 각 Lambda → 해당 DynamoDB 테이블

---

## 3. 색상 가이드 (AWS 공식 색상)

- **클라이언트**: 하늘색 (#e1f5ff)
- **CloudFront/S3**: 주황색 (#ff9900)
- **API Gateway**: 빨간색 (#ff4444)
- **Lambda**: 파란색 (#00a1c9)
- **Bedrock**: 보라색 (#8b5cf6)
- **DynamoDB**: 남색 (#4053d6)

---

## 4. 아이콘 추가 (선택)

Draw.io에서 AWS 아이콘 라이브러리 추가:
1. **File → Open Library from → Search**
2. "AWS" 검색
3. AWS Architecture 라이브러리 추가
4. 각 서비스에 해당 아이콘 추가

---

## 5. 추가 다이어그램: 화면 플로우

```mermaid
flowchart LR
    Login[로그인 화면]
    Chat[채팅 화면]
    Dashboard[관리자 대시보드]
    
    Login -->|일반 사용자| Chat
    Login -->|관리자| Chat
    Chat -->|관리자만| Dashboard
    
    subgraph ChatFeatures[채팅 기능]
        Inv[재고 확인]
        Quote[견적 비교]
        Order[발주 신청]
        List[발주 내역]
        Low[재고 부족]
    end
    
    Chat --> ChatFeatures
    
    subgraph DashboardTabs[대시보드 탭]
        OrderMgmt[발주 관리]
        ActivityLog[활동 로그]
    end
    
    Dashboard --> DashboardTabs
    
    subgraph OrderFilters[발주 필터]
        All[전체]
        Pending[승인 대기]
        Approved[승인됨]
        Rejected[거부됨]
    end
    
    OrderMgmt --> OrderFilters
```

---

## 파일 출력

- **Mermaid 코드**: 위 코드를 복사해서 Draw.io에 Import
- **PNG/SVG 출력**: Draw.io에서 File → Export as → PNG/SVG
- **공유 링크**: File → Publish → Link

이 다이어그램들을 구글 독스나 발표 자료에 추가할 수 있습니다!
