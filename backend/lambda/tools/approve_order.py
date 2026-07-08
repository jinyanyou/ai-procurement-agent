import boto3
import json
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
orders_table = dynamodb.Table('procurement-orders')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """발주 승인/거부 Tool"""

    print(f"Received event: {json.dumps(event, default=str)}")

    parameters = event.get('parameters', [])
    order_id = None
    action = None  # 'approve' or 'reject'
    approver_id = None
    approver_name = None
    reason = None

    for param in parameters:
        if param['name'] == 'orderId':
            order_id = param['value']
        elif param['name'] == 'action':
            action = param['value']
        elif param['name'] == 'approverId':
            approver_id = param['value']
        elif param['name'] == 'approverName':
            approver_name = param['value']
        elif param['name'] == 'reason':
            reason = param.get('value', '')

    if not order_id or not action:
        return create_error_response(event, "orderId와 action은 필수입니다")

    try:
        # 발주 조회
        response = orders_table.get_item(Key={'orderId': order_id})

        if 'Item' not in response:
            return create_error_response(event, f"발주번호 {order_id}를 찾을 수 없습니다")

        order = response['Item']

        # 이미 처리된 발주인지 확인
        if order.get('status') != 'PENDING_APPROVAL':
            return create_error_response(event, f"이 발주는 이미 처리되었습니다 (상태: {order.get('status')})")

        # 상태 업데이트
        new_status = 'APPROVED' if action == 'approve' else 'REJECTED'

        update_data = {
            'status': new_status,
            'approvedBy': approver_id or 'UNKNOWN',
            'approvedByName': approver_name or '알 수 없음',
            'approvedAt': datetime.now().isoformat()
        }

        if reason:
            update_data['approvalReason'] = reason

        # DynamoDB 업데이트
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, approvedBy = :approvedBy, approvedByName = :approvedByName, approvedAt = :approvedAt' +
                           (', approvalReason = :reason' if reason else ''),
            ExpressionAttributeNames={
                '#status': 'status'
            },
            ExpressionAttributeValues={
                ':status': new_status,
                ':approvedBy': approver_id or 'UNKNOWN',
                ':approvedByName': approver_name or '알 수 없음',
                ':approvedAt': datetime.now().isoformat(),
                **(({':reason': reason}) if reason else {})
            }
        )

        result = {
            'orderId': order_id,
            'action': action,
            'newStatus': new_status,
            'approvedBy': approver_name or '알 수 없음',
            'approvedAt': update_data['approvedAt'],
            'order': order
        }

        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 200,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps(result, cls=DecimalEncoder)
                    }
                }
            }
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return create_error_response(event, str(e))

def create_error_response(event, error_message):
    return {
        'messageVersion': '1.0',
        'response': {
            'actionGroup': event['actionGroup'],
            'apiPath': event['apiPath'],
            'httpMethod': event['httpMethod'],
            'httpStatusCode': 400,
            'responseBody': {
                'application/json': {
                    'body': json.dumps({'error': error_message})
                }
            }
        }
    }
