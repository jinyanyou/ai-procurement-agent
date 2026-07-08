import boto3
import json
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
logs_table = dynamodb.Table('procurement-activity-logs')
users_table = dynamodb.Table('procurement-users')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """활동 로그 조회 (관리자 전용)"""

    print(f"Received event: {json.dumps(event, default=str)}")

    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})
    except:
        body = event.get('body', {})

    user_id = body.get('userId')
    user_role = body.get('userRole')
    limit = int(body.get('limit', 50))

    # 관리자 권한 확인
    if user_role != 'admin':
        return create_response(403, {'error': '관리자 권한이 필요합니다'})

    try:
        # 로그 조회
        response = logs_table.scan(Limit=limit)
        logs = response.get('Items', [])

        # 생성일 기준 내림차순 정렬
        logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)

        # 사용자 정보 추가 (캐싱으로 성능 개선)
        user_cache = {}
        for log in logs:
            user_id = log.get('userId', 'UNKNOWN')

            # 시스템 로그
            if user_id == 'SYSTEM':
                log['userName'] = '시스템'
                log['userDepartment'] = ''
                continue

            # 이미 로그에 사용자 이름이 있으면 사용
            if 'userName' in log and log['userName']:
                continue

            # 캐시에서 찾기
            if user_id in user_cache:
                log['userName'] = user_cache[user_id]['name']
                log['userDepartment'] = user_cache[user_id]['department']
                continue

            # DynamoDB에서 조회 (get_item이 scan보다 빠름)
            try:
                # userId로 직접 조회 시도
                user_response = users_table.get_item(Key={'userId': user_id})

                if 'Item' in user_response:
                    user = user_response['Item']
                    user_cache[user_id] = {
                        'name': user.get('name', '알 수 없음'),
                        'department': user.get('department', '')
                    }
                    log['userName'] = user_cache[user_id]['name']
                    log['userDepartment'] = user_cache[user_id]['department']
                else:
                    # 못 찾은 경우 details에서 이름 추출 시도
                    details = log.get('details', '')
                    if '님' in details:
                        name = details.split('님')[0].split()[-1]
                        log['userName'] = name
                        log['userDepartment'] = ''
                    else:
                        log['userName'] = f'알 수 없음({user_id})'
                        log['userDepartment'] = ''
            except Exception as e:
                print(f"Error loading user {user_id}: {str(e)}")
                log['userName'] = f'오류({user_id})'
                log['userDepartment'] = ''

        return create_response(200, {
            'logs': logs,
            'count': len(logs)
        })

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

        return create_response(500, {
            'error': '로그 조회 중 오류가 발생했습니다',
            'message': str(e)
        })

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
        'body': json.dumps(body, ensure_ascii=False, cls=DecimalEncoder)
    }
