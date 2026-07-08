import boto3
import json
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('procurement-inventory')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """재고 조회 Tool"""

    print(f"Received event: {json.dumps(event, default=str)}")

    # Bedrock Agent에서 전달한 파라미터
    parameters = event.get('parameters', [])
    part_id = None
    for param in parameters:
        if param['name'] == 'partId':
            part_id = param['value']

    if not part_id:
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 400,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'error': 'partId is required'})
                    }
                }
            }
        }

    try:
        # DynamoDB에서 재고 조회
        response = table.get_item(Key={'partId': part_id})

        if 'Item' not in response:
            return {
                'messageVersion': '1.0',
                'response': {
                    'actionGroup': event['actionGroup'],
                    'apiPath': event['apiPath'],
                    'httpMethod': event['httpMethod'],
                    'httpStatusCode': 404,
                    'responseBody': {
                        'application/json': {
                            'body': json.dumps({'error': f'Part {part_id} not found'})
                        }
                    }
                }
            }

        item = response['Item']

        # 안전재고 체크
        shortage = max(0, item['safetyStock'] - item['quantity'])
        days_until_empty = int(item['quantity'] / (item['monthlyUsage'] / 30)) if item['monthlyUsage'] > 0 else 999

        result = {
            'partId': item['partId'],
            'partName': item['partName'],
            'spec': item['spec'],
            'currentQuantity': item['quantity'],
            'safetyStock': item['safetyStock'],
            'shortage': shortage,
            'monthlyUsage': item['monthlyUsage'],
            'daysUntilEmpty': days_until_empty,
            'location': item['location'],
            'unitPrice': float(item['unitPrice']),
            'needsOrder': item['quantity'] < item['safetyStock']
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
