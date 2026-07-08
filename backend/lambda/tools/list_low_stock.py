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
    """재고 부족 부품 목록 조회"""

    print(f"Received event: {json.dumps(event, default=str)}")

    try:
        # 전체 재고 조회
        response = table.scan()
        items = response.get('Items', [])

        # 안전재고 미달 부품 필터링
        low_stock_items = []
        for item in items:
            # currentQuantity와 quantity 둘 다 확인
            current_qty = int(item.get('currentQuantity', item.get('quantity', 0)))
            safety_stock = int(item.get('safetyStock', 0))

            if current_qty < safety_stock:
                shortage = safety_stock - current_qty

                # 예상 소진일 계산
                monthly_usage = int(item.get('monthlyUsage', 0))
                if monthly_usage > 0:
                    daily_usage = monthly_usage / 30
                    days_until_empty = int(current_qty / daily_usage)
                else:
                    days_until_empty = 999

                low_stock_items.append({
                    'partId': item['partId'],
                    'partName': item.get('partName', item['partId']),
                    'currentQuantity': current_qty,
                    'safetyStock': safety_stock,
                    'shortage': shortage,
                    'location': item.get('location', '알 수 없음'),
                    'unitPrice': float(item.get('unitPrice', 0)),
                    'daysUntilEmpty': days_until_empty
                })

        # 부족량 기준 내림차순 정렬
        low_stock_items.sort(key=lambda x: x['shortage'], reverse=True)

        result = {
            'lowStockItems': low_stock_items,
            'count': len(low_stock_items)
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
