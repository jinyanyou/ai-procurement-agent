import boto3
import json
import uuid
from datetime import datetime, timedelta

dynamodb = boto3.resource('dynamodb')
users_table = dynamodb.Table('procurement-users')
logs_table = dynamodb.Table('procurement-activity-logs')

def lambda_handler(event, context):
    """로그인 처리"""

    print(f"Received event: {json.dumps(event, default=str)}")

    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})
    except:
        body = event.get('body', {})

    username = body.get('username', '')
    password = body.get('password', '')

    if not username or not password:
        return create_response(400, {'error': 'Username and password are required'})

    try:
        # 사용자 조회
        response = users_table.scan(
            FilterExpression='username = :username',
            ExpressionAttributeValues={':username': username}
        )

        users = response.get('Items', [])

        if not users:
            # 로그인 실패 로그
            log_activity('SYSTEM', 'LOGIN_FAILED', f'존재하지 않는 사용자: {username}')
            return create_response(401, {'error': '아이디 또는 비밀번호가 올바르지 않습니다'})

        user = users[0]

        # 비밀번호 확인 (실제로는 해시 비교해야 함)
        if user['password'] != password:
            # 로그인 실패 로그
            log_activity(user['userId'], 'LOGIN_FAILED', f'잘못된 비밀번호: {username}')
            return create_response(401, {'error': '아이디 또는 비밀번호가 올바르지 않습니다'})

        # 세션 토큰 생성 (간단 버전)
        session_token = f"SESSION-{uuid.uuid4().hex[:16].upper()}"

        # 로그인 성공 로그
        log_activity(user['userId'], 'LOGIN_SUCCESS', f"{user['name']} 로그인 성공")

        return create_response(200, {
            'success': True,
            'sessionToken': session_token,
            'user': {
                'userId': user['userId'],
                'username': user['username'],
                'name': user['name'],
                'role': user['role'],
                'department': user['department'],
                'email': user.get('email', ''),
                'approvalPermission': user.get('approvalPermission', False)
            }
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

        return create_response(500, {
            'error': '로그인 처리 중 오류가 발생했습니다',
            'message': str(e)
        })

def log_activity(user_id, action, details):
    """활동 로그 기록"""
    try:
        log_id = f"LOG-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8].upper()}"

        logs_table.put_item(Item={
            'logId': log_id,
            'userId': user_id,
            'action': action,
            'details': details,
            'timestamp': datetime.now().isoformat(),
            'createdAt': datetime.now().isoformat()
        })
    except Exception as e:
        print(f"Log error: {str(e)}")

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
