# Bedrock Agent 설정 가이드

## 현재 상태

✅ **완료된 작업:**
- DynamoDB 테이블 3개 생성 완료
- Lambda 함수 3개 배포 완료
- Action Groups 3개 생성 완료
- API Gateway 생성 완료
- React 프론트엔드 실행 중 (localhost:3000)

⚠️ **남은 작업:**
- Bedrock Agent에 IAM Role 설정
- Agent Prepare

---

## 🎯 AWS Console에서 완료해야 할 단계

### Step 1: Bedrock Agent에 Role 할당

1. **AWS Console 접속**
   - https://console.aws.amazon.com/bedrock

2. **Agents 메뉴로 이동**
   - 왼쪽 사이드바 → **Agents**

3. **procurement-agent 선택**
   - Agent ID: `AASMQLIKUK`

4. **"Edit in Agent builder" 클릭**
   - 우측 상단의 파란색 버튼

5. **Agent resource role 설정**
   - **"Agent resource role"** 드롭다운 찾기
   - 두 가지 옵션:
     - **옵션 A (권장)**: "Create and use a new service role" 선택
       → AWS가 자동으로 필요한 권한을 가진 Role 생성
     - **옵션 B**: 기존 Role 선택
       → `AmazonBedrockExecutionRoleForAgents_teamproj` 또는
       → `BedrockAgentCoreExecutionRole_dusdn`

6. **"Save" 클릭**
   - 하단의 Save 버튼

---

### Step 2: Agent Prepare (준비)

1. **"Prepare" 버튼 클릭**
   - 우측 상단의 주황색 "Prepare" 버튼
   - 또는 "Save and prepare" 선택

2. **준비 완료 대기**
   - 약 1-2분 소요
   - Status가 "NOT_PREPARED" → "PREPARED"로 변경됨

3. **확인**
   - Action groups 섹션에서 3개 확인:
     - ✅ check-inventory
     - ✅ compare-quotations
     - ✅ create-order

---

## 🧪 테스트 방법

### 방법 1: AWS Console 내 테스트

1. **Agent 상세 페이지에서**
2. **"Test" 버튼 클릭** (우측 상단)
3. **테스트 메시지 입력:**
   ```
   ECAP-2516 재고 확인해줘
   ```
4. **응답 확인**

---

### 방법 2: React 프론트엔드 테스트

1. **브라우저에서 접속**
   ```
   http://localhost:3000
   ```

2. **테스트 시나리오:**

   **시나리오 1: 재고 확인**
   ```
   ECAP-2516 재고 확인해줘
   ```
   **예상 응답:**
   ```
   현재 850개 보유 중입니다.
   안전재고 1000개 미달입니다.
   발주가 필요합니다.
   ```

   **시나리오 2: 견적 비교**
   ```
   ECAP-2516 견적 비교해줘
   ```
   **예상 응답:**
   ```
   3개 공급사 견적을 비교했습니다.
   1. 대구전자부품 (850원/5일) ⭐ 추천
   2. 포항전자 (820원/7일)
   3. 경산부품상사 (900원/3일)
   ```

   **시나리오 3: 발주 신청**
   ```
   대구전자로 2000개 발주해줘
   ```
   **예상 응답:**
   ```
   발주 정보 확인
   - 부품: ECAP-2516
   - 수량: 2000개
   - 총액: 1,700,000원
   발주 신청하시겠습니까?
   ```

---

### 방법 3: curl 테스트

```bash
curl -X POST https://204s9nimz0.execute-api.us-east-1.amazonaws.com/prod/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"ECAP-2516 재고 확인해줘","sessionId":"test-1"}'
```

---

## 📊 시스템 구성

```
[React Frontend]
    ↓ (http://localhost:3000)
[API Gateway]
    ↓ (https://204s9nimz0.execute-api.us-east-1.amazonaws.com/prod/chat)
[Lambda: chat_handler]
    ↓
[Bedrock Agent: AASMQLIKUK]
    ├─ Action Group: check-inventory → Lambda: procurement-check-inventory
    ├─ Action Group: compare-quotations → Lambda: procurement-compare-quotations
    └─ Action Group: create-order → Lambda: procurement-create-order
         ↓
[DynamoDB]
    ├─ procurement-inventory
    ├─ procurement-suppliers
    └─ procurement-orders
```

---

## 🔍 생성된 리소스 목록

### DynamoDB 테이블
- `procurement-inventory` (재고)
- `procurement-suppliers` (공급사)
- `procurement-orders` (발주)

### Lambda 함수
- `procurement-check-inventory`
- `procurement-compare-quotations`
- `procurement-create-order`
- `procurement-chat-handler`

### Bedrock Agent
- Agent ID: `AASMQLIKUK`
- Agent Alias ID: `TSTALIASID`
- Action Groups: 3개

### API Gateway
- API ID: `204s9nimz0`
- Stage: `prod`
- Endpoint: `https://204s9nimz0.execute-api.us-east-1.amazonaws.com/prod/chat`

---

## ⚠️ 문제 해결

### "Agent is not found" 오류
→ Agent를 Prepare하지 않았을 때 발생
→ **해결**: Console에서 "Prepare" 클릭

### "Agent roleArn cannot be null" 오류
→ Agent에 IAM Role이 설정되지 않았을 때 발생
→ **해결**: Step 1 참조

### CORS 오류 (프론트엔드)
→ API Gateway CORS 설정 문제
→ 이미 설정되어 있으므로 발생하지 않음

---

## 📝 체크리스트

- [ ] AWS Console에서 Agent Role 설정
- [ ] Agent Prepare 완료
- [ ] AWS Console에서 테스트 성공
- [ ] React 프론트엔드에서 테스트 성공
- [ ] 재고 확인 시나리오 테스트
- [ ] 견적 비교 시나리오 테스트
- [ ] 발주 신청 시나리오 테스트

---

**작성일**: 2026-07-07  
**팀**: 7팀  
**프로젝트**: 부품 재고 지능형 발주 Agent
