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
    """발주 내역 조회 Tool"""

    print(f"Received event: {json.dumps(event, default=str)}")

    parameters = event.get('parameters', [])
    part_id = None
    limit = 10

    for param in parameters:
        if param['name'] == 'partId':
            part_id = param['value']
        elif param['name'] == 'limit':
            try:
                limit = int(param['value'])
            except:
                limit = 10

    try:
        # 발주 내역 조회
        if part_id:
            # 특정 부품의 발주 내역
            response = orders_table.scan(
                FilterExpression='partId = :pid',
                ExpressionAttributeValues={':pid': part_id},
                Limit=limit
            )
        else:
            # 최근 발주 내역
            response = orders_table.scan(Limit=limit)

        orders = response.get('Items', [])

        # 생성일 기준 내림차순 정렬
        orders.sort(key=lambda x: x.get('createdAt', ''), reverse=True)

        result = {
            'orders': orders,
            'count': len(orders)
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
