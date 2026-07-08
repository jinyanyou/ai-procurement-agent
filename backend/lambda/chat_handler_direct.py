import boto3
import json
import re
import uuid
from datetime import datetime, timezone, timedelta
from langchain_aws import ChatBedrock
from langchain_core.messages import SystemMessage, HumanMessage

# 한국 시간대 (UTC+9)
KST = timezone(timedelta(hours=9))

# Lambda 클라이언트
lambda_client = boto3.client('lambda', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# LangChain Bedrock Chat 모델
chat = ChatBedrock(
    model_id='us.anthropic.claude-sonnet-4-20250514-v1:0',
    region_name='us-east-1',
    model_kwargs={
        'temperature': 0.3,
        'max_tokens': 500
    }
)

# 세션 메모리를 DynamoDB에 저장
sessions_table = dynamodb.Table('procurement-sessions')

def get_session_memory(session_id):
    """세션 메모리 조회"""
    try:
        response = sessions_table.get_item(Key={'sessionId': session_id})
        if 'Item' in response:
            return response['Item'].get('memory', {})
    except:
        pass
    return {}

def save_session_memory(session_id, memory):
    """세션 메모리 저장"""
    try:
        sessions_table.put_item(Item={
            'sessionId': session_id,
            'memory': memory,
            'lastUpdated': datetime.now(KST).isoformat()
        })
    except Exception as e:
        print(f"Session save error: {str(e)}")

def analyze_intent_with_claude(user_message, part_id_from_session=None):
    """LangChain을 사용해서 사용자 의도 파악"""
    try:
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
}

예시:
- "ECAP-2516 재고 확인해줘" → {"intent": "CHECK_INVENTORY", "entities": {"partId": "ECAP-2516"}, "confidence": 1.0}
- "재고 부족한 부품 알려줘" → {"intent": "CHECK_LOW_STOCK", "entities": {}, "confidence": 1.0}
- "견적 비교해줘" → {"intent": "COMPARE_QUOTATION", "entities": {}, "confidence": 0.9}
- "대구전자로 2000개 발주" → {"intent": "CREATE_ORDER", "entities": {"quantity": 2000, "supplierName": "대구전자"}, "confidence": 0.95}"""

        user_prompt = f"""사용자 메시지: "{user_message}"
"""
        if part_id_from_session:
            user_prompt += f"\n참고: 이전 대화에서 언급된 부품 ID는 '{part_id_from_session}' 입니다."

        user_prompt += "\n\nJSON으로만 응답하세요. 다른 설명은 불필요합니다."

        # LangChain ChatBedrock 호출
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        response = chat.invoke(messages)
        claude_response = response.content

        # JSON 추출 (```json ``` 제거)
        json_match = re.search(r'\{.*\}', claude_response, re.DOTALL)
        if json_match:
            intent_data = json.loads(json_match.group())
            return intent_data

        return {"intent": "GENERAL_QUESTION", "entities": {}, "confidence": 0.5}

    except Exception as e:
        print(f"Claude intent analysis error: {str(e)}")
        return {"intent": "GENERAL_QUESTION", "entities": {}, "confidence": 0.0}

def log_activity(user_id, action, details):
    """활동 로그 기록"""
    try:
        logs_table = dynamodb.Table('procurement-activity-logs')
        now_kst = datetime.now(KST)
        log_id = f"LOG-{now_kst.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8].upper()}"

        logs_table.put_item(Item={
            'logId': log_id,
            'userId': user_id if user_id else 'ANONYMOUS',
            'action': action,
            'details': details,
            'timestamp': now_kst.isoformat(),
            'createdAt': now_kst.isoformat()
        })
    except Exception as e:
        print(f"Log error: {str(e)}")

def lambda_handler(event, context):
    """
    Bedrock Agent 없이 직접 Lambda 함수들을 호출하는 간단한 라우터
    Cognito 인증 정보를 API Gateway에서 자동으로 받음
    """

    print(f"Received event type: {type(event)}")
    print(f"Event keys: {event.keys() if isinstance(event, dict) else 'NOT A DICT'}")

    # Cognito에서 인증된 사용자 정보 추출
    cognito_claims = event.get('requestContext', {}).get('authorizer', {}).get('claims', {})
    print(f"Cognito claims: {cognito_claims}")

    try:
        body_raw = event.get('body', {})
        print(f"Body type: {type(body_raw)}, Body: {body_raw}")
        body = json.loads(body_raw) if isinstance(body_raw, str) else body_raw
        print(f"Parsed body: {body}")
    except Exception as e:
        print(f"Body parse error: {str(e)}")
        body = event.get('body', {})

    user_message = body.get('message', '')
    user_message_lower = user_message.lower()
    session_id = body.get('sessionId', 'default-session')

    # Cognito claims에서 사용자 정보 가져오기 (body의 정보보다 우선)
    user_id = cognito_claims.get('cognito:username') or body.get('userId')
    user_name = cognito_claims.get('name') or body.get('userName', '익명')
    user_role = cognito_claims.get('custom:role') or body.get('userRole', 'user')
    approval_permission = cognito_claims.get('custom:approvalPermission') == 'true' or body.get('approvalPermission', False)

    if not user_message:
        return create_response(400, {'error': 'Message is required'})

    # 세션 메모리 로드
    session_memory = get_session_memory(session_id)

    try:
        # 먼저 부품 ID 추출 시도 (원본 메시지에서 추출 - 대소문자 보존)
        part_id = extract_part_id(user_message)

        # 부품 ID가 추출되면 세션에 저장
        if part_id:
            session_memory['last_part_id'] = part_id
            session_memory['last_part_timestamp'] = datetime.now().isoformat()
            save_session_memory(session_id, session_memory)
            print(f"[SESSION] Saved part_id: {part_id}")

        # 부품 ID가 없으면 세션 메모리에서 가져오기
        if not part_id and 'last_part_id' in session_memory:
            # 5분 이내 세션만 유효
            try:
                last_time = datetime.fromisoformat(session_memory.get('last_part_timestamp', ''))
                time_diff = (datetime.now() - last_time).total_seconds()
                if time_diff < 300:  # 5분
                    part_id = session_memory['last_part_id']
                    print(f"[SESSION] Restored part_id: {part_id} (age: {int(time_diff)}s)")
                else:
                    print(f"[SESSION] Expired (age: {int(time_diff)}s)")
            except:
                part_id = session_memory.get('last_part_id')
                print(f"[SESSION] Restored part_id (no timestamp): {part_id}")

        # Claude를 사용한 의도 분석
        intent_result = analyze_intent_with_claude(user_message, part_id)
        intent = intent_result.get('intent', 'GENERAL_QUESTION')
        entities = intent_result.get('entities', {})

        print(f"[INTENT] {intent}, entities: {entities}, confidence: {intent_result.get('confidence', 0)}")

        # entities에서 부품 ID 추출 (Claude가 찾은 경우)
        if not part_id and entities.get('partId'):
            part_id = entities['partId']
            # 세션에 저장
            session_memory['last_part_id'] = part_id
            session_memory['last_part_timestamp'] = datetime.now().isoformat()
            save_session_memory(session_id, session_memory)

        # 의도에 따라 라우팅
        if intent == 'APPROVE_ORDER' or intent == 'REJECT_ORDER' or '승인' in user_message_lower or '거부' in user_message_lower or 'approve' in user_message_lower or 'reject' in user_message_lower:
            # 발주 승인/거부
            # user_role과 approval_permission은 이미 상단에서 Cognito claims로 추출됨
            reply = handle_order_approval(user_message, user_id, user_name, user_role, approval_permission)

        elif intent == 'CHECK_LOW_STOCK':
            # 재고 부족 부품 조회
            log_activity(user_id, 'LOW_STOCK_CHECK', f'{user_name}님이 재고 부족 부품 조회')
            reply = handle_low_stock_check()

        elif intent == 'LIST_ORDERS':
            # 발주 내역 조회
            log_activity(user_id, 'ORDER_LIST', f'{user_name}님이 발주 내역 조회' + (f' (부품: {part_id})' if part_id else ''))
            reply = handle_order_list(part_id)

        elif intent == 'COMPARE_QUOTATION':
            if part_id:
                log_activity(user_id, 'QUOTATION_COMPARE', f'{user_name}님이 {part_id} 견적 비교')
                reply = handle_quotation_compare(part_id)
            else:
                reply = "어떤 부품의 견적을 비교하시겠습니까?"

        elif intent == 'CHECK_INVENTORY':
            # 재고 확인
            if part_id:
                log_activity(user_id, 'INVENTORY_CHECK', f'{user_name}님이 {part_id} 재고 조회')
                reply = handle_inventory_check(part_id)
            else:
                reply = "어떤 부품의 재고를 확인하시겠습니까?"

        elif intent == 'CREATE_ORDER':
            reply = handle_order_create(user_message, user_id, user_name)

        elif intent == 'GENERAL_QUESTION' and part_id:
            # 부품 ID만 입력한 경우 -> 자동으로 재고 확인
            log_activity(user_id, 'INVENTORY_CHECK', f'{user_name}님이 {part_id} 재고 조회')
            reply = handle_inventory_check(part_id)

        elif intent == 'GENERAL_QUESTION':
            reply = """안녕하세요! 구매 담당 AI입니다. 😊

무엇을 도와드릴까요?

📦 재고 확인
예) "ECAP-2516 재고 확인해줘"

💰 견적 비교
예) "ECAP-2516 견적 비교해줘"

📝 발주 신청
예) "ECAP-2516 대구전자로 2000개 발주해줘"

📋 발주 내역 조회
예) "발주 내역 보여줘" 또는 "ECAP-2516 발주 이력"

💡 사용 가능한 부품 ID:
- ECAP-2516 (세라믹 커패시터)
- RES-0805-10K (칩 저항)
- IC-ATmega328P (마이크로컨트롤러)
- LED-5MM-RED (LED)
- CONN-USB-C (USB 커넥터)"""

        return create_response(200, {
            'reply': reply,
            'sessionId': session_id
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

        return create_response(500, {
            'error': str(e),
            'message': '죄송합니다. 오류가 발생했습니다.'
        })

def extract_part_id(message):
    """메시지에서 부품 ID 추출"""
    # 정확한 부품 ID 매핑 (DynamoDB 키와 일치)
    KNOWN_PARTS = {
        'ecap-2516': 'ECAP-2516',
        'res-0805-10k': 'RES-0805-10K',
        'ic-atmega328p': 'IC-ATmega328P',
        'led-5mm-red': 'LED-5MM-RED',
        'conn-usb-c': 'CONN-USB-C'
    }

    # 대소문자 무시 패턴 찾기
    patterns = [
        r'ECAP-\d+',
        r'RES-\d+-\w+',
        r'IC-[\w]+',
        r'LED-[\w-]+',
        r'CONN-[\w-]+'
    ]

    for pattern in patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            found_id = match.group(0)
            # 알려진 부품이면 정규화된 ID 반환, 아니면 원본 반환
            normalized_key = found_id.lower()
            return KNOWN_PARTS.get(normalized_key, found_id)

    return None

def handle_low_stock_check():
    """재고 부족 부품 조회"""
    try:
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/inventory/low-stock",
            "httpMethod": "GET",
            "parameters": []
        }

        response = lambda_client.invoke(
            FunctionName='procurement-list-low-stock',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())

        if 'errorMessage' in result:
            return f"조회 실패: {result['errorMessage']}"

        if result.get('response', {}).get('httpStatusCode') != 200:
            return "재고 부족 부품 조회에 실패했습니다."

        data = json.loads(result['response']['responseBody']['application/json']['body'])

        if data['count'] == 0:
            return "✅ 안전재고 미달 부품이 없습니다. 모든 부품의 재고가 충분합니다."

        # 테이블 데이터로 반환
        table_data = {
            'type': 'low_stock_table',
            'items': data['lowStockItems'],
            'count': data['count']
        }

        return json.dumps(table_data, ensure_ascii=False)

    except Exception as e:
        return f"재고 부족 부품 조회 중 오류가 발생했습니다: {str(e)}"

def handle_inventory_check(part_id):
    """재고 조회"""
    try:
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/inventory/check",
            "httpMethod": "POST",
            "parameters": [
                {"name": "partId", "type": "string", "value": part_id}
            ]
        }

        response = lambda_client.invoke(
            FunctionName='procurement-check-inventory',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())

        # 에러 체크
        if 'errorMessage' in result:
            return f"재고 조회 실패: {result['errorMessage']}"

        if result.get('response', {}).get('httpStatusCode') != 200:
            return f"재고 조회 실패: 부품을 찾을 수 없습니다."

        data = json.loads(result['response']['responseBody']['application/json']['body'])

        # 테이블 데이터로 반환
        table_data = {
            'type': 'inventory_table',
            'partName': data.get('partName', data.get('partId', '알 수 없음')),
            'partId': part_id,
            'currentQuantity': int(data.get('currentQuantity', 0)),
            'safetyStock': int(data.get('safetyStock', 0)),
            'shortage': int(data.get('shortage', 0)),
            'location': data.get('location', '알 수 없음'),
            'monthlyUsage': int(data.get('monthlyUsage', 0)),
            'dailyUsage': int(data.get('monthlyUsage', 0) / 30),
            'daysUntilEmpty': data.get('daysUntilEmpty', 0),
            'unitPrice': int(data.get('unitPrice', 0)),
            'needsOrder': data.get('needsOrder', False)
        }

        return json.dumps(table_data, ensure_ascii=False)

    except Exception as e:
        return f"재고 조회 중 오류가 발생했습니다: {str(e)}"

def handle_quotation_compare(part_id):
    """견적 비교"""
    try:
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/quotations/compare",
            "httpMethod": "POST",
            "parameters": [
                {"name": "partId", "type": "string", "value": part_id}
            ]
        }

        response = lambda_client.invoke(
            FunctionName='procurement-compare-quotations',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())
        data = json.loads(result['response']['responseBody']['application/json']['body'])

        suppliers = data.get('quotes', data.get('suppliers', []))
        recommended_id = data.get('recommendedSupplier')
        recommended_name = data.get('recommendedSupplierName', '')

        # 표 데이터를 구조화된 형태로 반환
        table_data = {
            'type': 'quotation_table',
            'partId': part_id,
            'suppliers': [],
            'recommendedName': recommended_name,
            'recommendedReason': data.get('recommendedReason', '가격과 납기의 균형이 가장 좋습니다.')
        }

        for supplier in suppliers:
            is_recommended = supplier['supplierId'] == recommended_id
            table_data['suppliers'].append({
                'name': supplier['name'],
                'pricePerUnit': int(supplier['pricePerUnit']),
                'leadTimeDays': supplier['leadTimeDays'],
                'minOrderQty': int(supplier['minOrderQty']),
                'totalAmount': int(supplier.get('totalAmount', supplier.get('totalPrice', 0))),
                'score': float(supplier['score']),
                'isRecommended': is_recommended
            })

        # JSON으로 반환 (프론트엔드에서 파싱)
        return json.dumps(table_data, ensure_ascii=False)

    except Exception as e:
        return f"견적 비교 중 오류가 발생했습니다: {str(e)}"

def handle_order_create(message, user_id=None, user_name=None):
    """발주 생성"""
    try:
        # 메시지에서 정보 추출
        part_id = extract_part_id(message)

        # 공급사 이름 추출
        supplier_name = None

        if '대구전자' in message:
            supplier_name = '대구전자부품'
        elif '포항전자' in message:
            supplier_name = '포항전자'
        elif '경산' in message:
            supplier_name = '경산부품상사'
        elif '서울전자' in message:
            supplier_name = '서울전자부품'

        # 수량 추출
        quantity = None
        import re
        # "1000개" 또는 "1000" 형태 모두 인식
        qty_match = re.search(r'(\d+)\s*개?', message)
        if qty_match:
            quantity = int(qty_match.group(1))

        # 필수 정보 확인
        if not part_id:
            return "어떤 부품을 발주하시겠습니까?\n예) \"ECAP-2516 대구전자로 2000개 발주해줘\""

        if not supplier_name:
            return f"{part_id} 발주를 위해 공급사를 선택해주세요.\n먼저 '견적 비교'를 해보시겠습니까?"

        if not quantity:
            return f"{part_id}를 {supplier_name}에서 몇 개 발주하시겠습니까?"

        # 공급사 정보 조회 (supplier_name과 part_id로 찾기)
        suppliers_table = dynamodb.Table('procurement-suppliers')

        # 해당 부품을 공급하는 공급사 찾기
        supplier_response = suppliers_table.scan(
            FilterExpression='partId = :pid AND #n = :name',
            ExpressionAttributeNames={
                '#n': 'name'
            },
            ExpressionAttributeValues={
                ':pid': part_id,
                ':name': supplier_name
            }
        )

        items = supplier_response.get('Items', [])
        if not items:
            return f"{supplier_name}에서 {part_id}를 공급하지 않습니다. 견적 비교를 다시 확인해주세요."

        supplier = items[0]
        supplier_id = supplier['supplierId']

        # Lambda 호출하여 발주 생성
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/order/create",
            "httpMethod": "POST",
            "parameters": [
                {"name": "partId", "type": "string", "value": part_id},
                {"name": "supplierId", "type": "string", "value": supplier_id},
                {"name": "quantity", "type": "integer", "value": str(quantity)},
                {"name": "pricePerUnit", "type": "number", "value": str(float(supplier['pricePerUnit']))},
                {"name": "supplierName", "type": "string", "value": supplier['name']},
                {"name": "leadTimeDays", "type": "integer", "value": str(int(supplier.get('leadTimeDays', 7)))},
                {"name": "userId", "type": "string", "value": user_id or "UNKNOWN"},
                {"name": "userName", "type": "string", "value": user_name or "알 수 없음"}
            ]
        }

        response = lambda_client.invoke(
            FunctionName='procurement-create-order',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())

        if 'errorMessage' in result:
            return f"발주 생성 실패: {result['errorMessage']}"

        if result.get('response', {}).get('httpStatusCode') != 200:
            return f"발주 생성에 실패했습니다."

        data = json.loads(result['response']['responseBody']['application/json']['body'])

        # 발주 생성 로그 기록
        log_activity(
            user_id,
            'ORDER_CREATE',
            f"{user_name or '알수없음'}님이 {part_id} {quantity}개를 {supplier_name}에 {int(data['totalAmount']):,}원으로 발주 신청 (발주번호: {data['orderId']})"
        )

        # 테이블 데이터로 반환
        table_data = {
            'type': 'order_created_table',
            'orderId': data['orderId'],
            'partId': part_id,
            'supplierName': supplier_name,
            'quantity': quantity,
            'pricePerUnit': int(data.get('pricePerUnit', 0)),
            'totalAmount': int(data['totalAmount']),
            'deliveryDate': data.get('deliveryDate', 'N/A'),
            'status': data.get('status', 'PENDING_APPROVAL'),
            'statusText': '승인 대기' if data.get('status') == 'PENDING_APPROVAL' else data.get('status')
        }

        return json.dumps(table_data, ensure_ascii=False)

    except Exception as e:
        print(f"Error in handle_order_create: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"발주 생성 중 오류가 발생했습니다: {str(e)}"

def handle_order_approval(message, user_id, user_name, user_role, approval_permission):
    """발주 승인/거부 처리"""
    try:
        # 권한 확인 - 관리자 또는 승인 권한이 있는 사용자
        has_approval_permission = (
            user_role == 'admin' or
            approval_permission == True
        )

        if not has_approval_permission:
            return "❌ 발주 승인 권한이 없습니다. 관리자 또는 승인 권한이 있는 사용자만 승인/거부할 수 있습니다."

        # 발주번호 추출
        order_id_match = re.search(r'PO-\d{8}-[A-Z0-9]+', message)
        if not order_id_match:
            return "발주번호를 찾을 수 없습니다.\n예) \"PO-20260707-879EC8 승인\" 또는 \"PO-20260707-879EC8 거부\""

        order_id = order_id_match.group(0)

        # 승인/거부 판단
        action = 'approve' if '승인' in message.lower() or 'approve' in message.lower() else 'reject'

        # 거부 사유 추출 (선택사항)
        reason = None
        if action == 'reject':
            # "거부 사유:" 또는 "이유:" 뒤의 텍스트 추출
            reason_match = re.search(r'(?:거부\s*사유|이유)[:：]\s*(.+)', message)
            if reason_match:
                reason = reason_match.group(1).strip()

        # Lambda 호출
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/order/approve",
            "httpMethod": "POST",
            "parameters": [
                {"name": "orderId", "type": "string", "value": order_id},
                {"name": "action", "type": "string", "value": action},
                {"name": "approverId", "type": "string", "value": user_id or "UNKNOWN"},
                {"name": "approverName", "type": "string", "value": user_name or "알 수 없음"}
            ]
        }

        if reason:
            payload["parameters"].append({"name": "reason", "type": "string", "value": reason})

        response = lambda_client.invoke(
            FunctionName='procurement-approve-order',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())

        if 'errorMessage' in result:
            return f"승인/거부 처리 실패: {result['errorMessage']}"

        if result.get('response', {}).get('httpStatusCode') != 200:
            error_body = json.loads(result['response']['responseBody']['application/json']['body'])
            return f"❌ {error_body.get('error', '처리에 실패했습니다')}"

        data = json.loads(result['response']['responseBody']['application/json']['body'])

        # 활동 로그 기록
        order = data.get('order', {})
        part_id = order.get('partId', 'N/A')
        quantity = int(order.get('quantity', 0))
        supplier_name = order.get('supplierName', 'N/A')

        if action == 'approve':
            log_activity(
                user_id,
                'ORDER_APPROVED',
                f"{user_name}님이 {order_id} 발주 승인 ({part_id} {quantity:,}개, {supplier_name})"
            )
            reply = f"""✅ 발주가 승인되었습니다!

━━━━━━━━━━━━━━━━━━━━━
📋 발주 정보
• 발주번호: {order_id}
• 부품: {part_id}
• 수량: {quantity:,}개
• 공급사: {supplier_name}
• 승인자: {user_name}
• 승인일시: {data.get('approvedAt', 'N/A')[:19].replace('T', ' ')}
━━━━━━━━━━━━━━━━━━━━━

발주 진행이 시작됩니다."""
        else:
            log_activity(
                user_id,
                'ORDER_REJECTED',
                f"{user_name}님이 {order_id} 발주 거부" + (f" (사유: {reason})" if reason else "")
            )
            reply = f"""❌ 발주가 거부되었습니다.

━━━━━━━━━━━━━━━━━━━━━
📋 발주 정보
• 발주번호: {order_id}
• 부품: {part_id}
• 수량: {quantity:,}개
• 공급사: {supplier_name}
• 거부자: {user_name}
• 거부일시: {data.get('approvedAt', 'N/A')[:19].replace('T', ' ')}"""

            if reason:
                reply += f"\n• 거부 사유: {reason}"

            reply += "\n━━━━━━━━━━━━━━━━━━━━━"

        return reply

    except Exception as e:
        print(f"Error in handle_order_approval: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"승인/거부 처리 중 오류가 발생했습니다: {str(e)}"

def handle_order_list(part_id=None):
    """발주 내역 조회"""
    try:
        payload = {
            "actionGroup": "procurement",
            "apiPath": "/order/list",
            "httpMethod": "GET",
            "parameters": []
        }

        if part_id:
            payload["parameters"].append({"name": "partId", "type": "string", "value": part_id})

        response = lambda_client.invoke(
            FunctionName='procurement-list-orders',
            InvocationType='RequestResponse',
            Payload=json.dumps(payload)
        )

        result = json.loads(response['Payload'].read())

        if 'errorMessage' in result:
            return f"발주 내역 조회 실패: {result['errorMessage']}"

        if result.get('response', {}).get('httpStatusCode') != 200:
            return f"발주 내역 조회에 실패했습니다."

        data = json.loads(result['response']['responseBody']['application/json']['body'])
        orders = data.get('orders', [])

        if not orders:
            if part_id:
                return f"{part_id}의 발주 내역이 없습니다."
            else:
                return "발주 내역이 없습니다. 첫 발주를 생성해보세요!"

        # 테이블 데이터로 변환
        order_items = []
        pending_count = 0

        for order in orders[:10]:  # 최근 10건
            status_text_map = {
                'PENDING_APPROVAL': '승인 대기',
                'APPROVED': '승인됨',
                'REJECTED': '거부됨',
                'DELIVERED': '배송완료'
            }

            order_items.append({
                'orderId': order['orderId'],
                'createdBy': order.get('createdByName', '알 수 없음'),
                'partId': order.get('partId', 'N/A'),
                'supplierName': order.get('supplierName', 'N/A'),
                'quantity': int(order.get('quantity', 0)),
                'totalAmount': int(order.get('totalAmount', 0)),
                'status': order.get('status', 'N/A'),
                'statusText': status_text_map.get(order.get('status', ''), order.get('status', 'N/A')),
                'createdAt': order.get('createdAt', 'N/A')[:10]
            })

            if order.get('status') == 'PENDING_APPROVAL':
                pending_count += 1

        table_data = {
            'type': 'order_list_table',
            'items': order_items,
            'count': data['count'],
            'pendingCount': pending_count,
            'showingCount': len(order_items)
        }

        return json.dumps(table_data, ensure_ascii=False)

    except Exception as e:
        print(f"Error in handle_order_list: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"발주 내역 조회 중 오류가 발생했습니다: {str(e)}"

def create_response(status_code, body):
    """API Gateway 응답 생성"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body, ensure_ascii=False)
    }
