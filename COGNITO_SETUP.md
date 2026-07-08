# Cognito 통합 완료

## 🎉 구현 완료 내역

### 1. Cognito User Pool 생성 ✅
- **User Pool ID**: `us-east-1_iPf9AlzDp`
- **User Pool Name**: `procurement-users`
- **Region**: `us-east-1`

#### 비밀번호 정책
- 최소 8자
- 소문자 필수
- 숫자 필수
- 대문자/특수문자 선택

#### 커스텀 속성
- `custom:role` - 사용자 역할 (admin/team_leader/user)
- `custom:department` - 부서
- `custom:approvalPermission` - 승인 권한 (true/false)

---

### 2. App Client 생성 ✅
- **Client ID**: `19s9vp6462fu5kk1pbvaqhejko`
- **Client Name**: `procurement-web-client`
- **Auth Flows**: 
  - ALLOW_USER_PASSWORD_AUTH
  - ALLOW_REFRESH_TOKEN_AUTH
- **Client Secret**: 없음 (웹 앱용)

---

### 3. 테스트 사용자 생성 ✅

| 사용자명 | 비밀번호 | 이름 | 역할 | 승인권한 |
|---------|---------|-----|------|---------|
| admin | admin123 | 관리자 | admin | true |
| kim | kimteam123 | 김팀장 | team_leader | true |
| lee | leeuser123 | 이대리 | user | false |

**참고**: 비밀번호가 기존보다 길어졌습니다 (Cognito 정책 준수)

---

### 4. API Gateway Cognito Authorizer 설정 ✅
- **Authorizer ID**: `y1scbc`
- **Type**: COGNITO_USER_POOLS
- **적용 엔드포인트**: `/chat POST`
- **Identity Source**: `Authorization` 헤더

#### 작동 방식
1. 클라이언트가 `Authorization: Bearer <JWT>` 헤더 포함하여 요청
2. API Gateway가 Cognito에 토큰 유효성 검증
3. 유효하면 Lambda로 요청 전달 (사용자 claims 포함)
4. 무효하면 401 Unauthorized 반환

---

### 5. Frontend - AWS Amplify 통합 ✅

#### 설치된 패키지
```bash
npm install aws-amplify @aws-amplify/ui-react
```

#### 설정 파일
**`frontend/src/aws-config.js`**:
```javascript
const awsConfig = {
  Auth: {
    Cognito: {
      userPoolId: 'us-east-1_iPf9AlzDp',
      userPoolClientId: '19s9vp6462fu5kk1pbvaqhejko',
      loginWith: {
        username: true,
      },
    }
  }
};
```

#### App.js 수정사항
- Amplify 초기화
- 페이지 로드 시 자동 인증 체크 (`getCurrentUser`)
- 세션이 있으면 자동 로그인
- 로딩 상태 추가

---

### 6. Login 컴포넌트 업데이트 ✅

#### 변경사항
- DynamoDB 기반 로그인 → Cognito `signIn` API 사용
- JWT 토큰 자동 발급
- 사용자 속성 (custom attributes) 자동 추출
- 에러 핸들링 개선:
  - `NotAuthorizedException`: 비밀번호 오류
  - `UserNotFoundException`: 사용자 없음

#### 데모 계정 버튼 업데이트
- admin / admin123
- kim / kimteam123
- lee / leeuser123

---

### 7. API 요청에 JWT 토큰 자동 첨부 ✅

#### Axios 인터셉터 설정
**`ChatBot.js`**:
```javascript
axios.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('idToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

#### 동작 원리
1. 로그인 성공 시 ID Token을 sessionStorage에 저장
2. 모든 API 요청에 자동으로 `Authorization` 헤더 추가
3. API Gateway가 토큰 검증 후 Lambda 호출

---

### 8. Lambda 함수 업데이트 ✅

#### chat_handler_direct.py 수정사항
```python
# Cognito claims에서 사용자 정보 자동 추출
cognito_claims = event.get('requestContext', {}).get('authorizer', {}).get('claims', {})

user_id = cognito_claims.get('cognito:username')
user_name = cognito_claims.get('name')
user_role = cognito_claims.get('custom:role')
approval_permission = cognito_claims.get('custom:approvalPermission') == 'true'
```

#### 장점
- 클라이언트에서 받은 userId/userRole이 아닌 **API Gateway가 검증한 정보** 사용
- 사용자가 임의로 역할 변경 불가 (보안 강화)
- DynamoDB users 테이블 조회 불필요

---

## 🔒 보안 개선 사항

### Before (DynamoDB 기반)
❌ 비밀번호 평문 저장  
❌ 브라우저 기반 세션 (새로고침 시 로그아웃)  
❌ 토큰 검증 없음  
❌ 클라이언트가 보낸 userId/userRole 그대로 신뢰  

### After (Cognito 기반)
✅ 비밀번호 자동 해싱 (bcrypt)  
✅ JWT 토큰 기반 인증  
✅ Refresh Token으로 자동 세션 연장  
✅ API Gateway에서 토큰 검증  
✅ Lambda는 검증된 claims만 사용  
✅ 새로고침해도 로그인 유지  

---

## 🚀 테스트 방법

### 1. 프론트엔드 시작
```bash
cd frontend
npm start
```

### 2. 로그인 테스트
- 브라우저에서 `http://localhost:3000` 접속
- 데모 계정 버튼 클릭 또는 수동 입력
- 로그인 성공 시 채팅 화면으로 이동

### 3. 기능 테스트
- "ECAP-2516 재고 확인"
- "견적 비교"
- "발주 내역"
- (관리자만) 발주 승인/거부

### 4. 토큰 확인
- 브라우저 개발자 도구 → Application → Session Storage
- `idToken` 확인 (JWT 형식)

### 5. API 호출 확인
- Network 탭 → `/chat` 요청
- Request Headers에 `Authorization: Bearer eyJ...` 확인

---

## 📊 Cognito vs DynamoDB 비교

| 항목 | DynamoDB | Cognito |
|------|----------|---------|
| 비밀번호 보안 | 평문/직접 해싱 | 자동 해싱 (bcrypt) |
| 토큰 관리 | 수동 구현 | JWT 자동 발급 |
| 세션 유지 | 브라우저만 | 자동 갱신 (Refresh Token) |
| MFA | 직접 구현 필요 | 내장 지원 |
| 비밀번호 재설정 | 직접 구현 | 이메일 자동 전송 |
| 소셜 로그인 | 매우 어려움 | 간단 (Google, 페이스북 등) |
| 감사 로그 | 직접 구현 | CloudTrail 연동 |
| 비용 | DynamoDB R/W 비용 | 월 50,000 MAU 무료 |

---

## 🔮 다음 단계 (선택 사항)

### Phase 2
- [ ] Cognito User Groups 생성 (Admins, TeamLeaders, Users)
- [ ] 비밀번호 재설정 기능 추가
- [ ] 이메일 인증 활성화

### Phase 3
- [ ] MFA (SMS 또는 TOTP 앱)
- [ ] 소셜 로그인 (Google, Microsoft)
- [ ] 관리자 대시보드에서 사용자 관리 UI

---

## 🐛 문제 해결

### 로그인 실패 시
1. Cognito User Pool에 사용자가 생성되었는지 확인
2. 비밀번호 정책 준수 확인 (최소 8자, 소문자+숫자)
3. User Status가 `CONFIRMED`인지 확인

### 401 Unauthorized 에러
1. `sessionStorage`에 `idToken`이 있는지 확인
2. 토큰 만료 여부 확인 (1시간 유효)
3. API Gateway Authorizer가 올바르게 설정되었는지 확인

### CORS 에러
- API Gateway에서 CORS 설정 확인
- OPTIONS 메서드 추가 필요

---

## 📝 설정 정보 요약

```bash
# Cognito
User Pool ID: us-east-1_iPf9AlzDp
Client ID: 19s9vp6462fu5kk1pbvaqhejko
Region: us-east-1

# API Gateway
API ID: 204s9nimz0
Authorizer ID: y1scbc
Stage: prod

# 테스트 계정
admin / admin123
kim / kimteam123
lee / leeuser123
```

---

**작성일**: 2026-07-08  
**버전**: 1.0  
**통합 완료**: ✅
