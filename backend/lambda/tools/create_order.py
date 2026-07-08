import boto3
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import uuid

# 한국 시간대 (UTC+9)
KST = timezone(timedelta(hours=9))

dynamodb = boto3.resource('dynamodb')
orders_table = dynamodb.Table('procurement-orders')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """발주 생성 Tool"""

    print(f"Received event: {json.dumps(event, default=str)}")

    parameters = event.get('parameters', [])
    params_dict = {}
    for param in parameters:
        params_dict[param['name']] = param['value']

    # 필수 파라미터 체크
    required_params = ['partId', 'supplierId', 'quantity', 'pricePerUnit']
    for param in required_params:
        if param not in params_dict:
            return {
                'messageVersion': '1.0',
                'response': {
                    'actionGroup': event['actionGroup'],
                    'apiPath': event['apiPath'],
                    'httpMethod': event['httpMethod'],
                    'httpStatusCode': 400,
                    'responseBody': {
                        'application/json': {
                            'body': json.dumps({'error': f'{param} is required'})
                        }
                    }
                }
            }

    try:
        now_kst = datetime.now(KST)
        # 발주 ID 생성
        order_id = f"PO-{now_kst.strftime('%Y%m%d')}-{str(uuid.uuid4())[:6].upper()}"

        # 총액 계산
        quantity = int(params_dict['quantity'])
        price_per_unit = float(params_dict['pricePerUnit'])
        total_amount = quantity * price_per_unit

        # 승인 레벨 결정
        if total_amount < 1000000:
            approval_level = 'TEAM_LEADER'
            approvers = ['김팀장']
        elif total_amount < 5000000:
            approval_level = 'DEPARTMENT'
            approvers = ['김팀장', '이부장']
        else:
            approval_level = 'EXECUTIVE'
            approvers = ['김팀장', '이부장', '박임원']

        # 납기일 계산
        lead_time = int(params_dict.get('leadTimeDays', 7))
        delivery_date = (now_kst + timedelta(days=lead_time)).strftime('%Y-%m-%d')

        # 발주 정보 저장
        order_item = {
            'orderId': order_id,
            'partId': params_dict['partId'],
            'partName': params_dict.get('partName', ''),
            'supplierId': params_dict['supplierId'],
            'supplierName': params_dict.get('supplierName', ''),
            'quantity': quantity,
            'pricePerUnit': Decimal(str(price_per_unit)),
            'totalAmount': Decimal(str(total_amount)),
            'status': 'PENDING_APPROVAL',
            'approvalLevel': approval_level,
            'approvers': approvers,
            'deliveryDate': delivery_date,
            'createdAt': now_kst.isoformat(),
            'createdBy': params_dict.get('userId', 'UNKNOWN'),  # 사용자 ID 저장
            'createdByName': params_dict.get('userName', '알 수 없음'),  # 사용자 이름 저장
            'reason': params_dict.get('reason', '재고 부족')
        }

        orders_table.put_item(Item=order_item)

        result = {
            'orderId': order_id,
            'totalAmount': total_amount,
            'approvalLevel': approval_level,
            'approvers': approvers,
            'deliveryDate': delivery_date,
            'status': 'PENDING_APPROVAL'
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

        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 500,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'error': str(e)})
                    }
                }
            }
        }
