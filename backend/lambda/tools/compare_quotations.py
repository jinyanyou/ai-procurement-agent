import boto3
import json
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('procurement-suppliers')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def calculate_score(supplier, quantity):
    """공급사 종합 점수 계산"""
    # 모든 값을 float로 변환
    price_per_unit = float(supplier['pricePerUnit'])
    lead_time_days = int(supplier['leadTimeDays'])
    quality_rating = float(supplier.get('qualityRating', 4.0))
    min_order_qty = int(supplier.get('minOrderQty', 1000))

    # 가격 점수 (40%)
    base_price = 850.0
    price_score = max(0.0, 100.0 - abs(price_per_unit - base_price) / 10.0)

    # 리드타임 점수 (30%)
    lead_time_score = max(0.0, 100.0 - lead_time_days * 10.0)

    # 품질 점수 (20%)
    quality_score = quality_rating * 20.0

    # 최소주문량 적합성 (10%)
    moq_score = 100.0 if quantity >= min_order_qty else 50.0

    total = (price_score * 0.4 +
             lead_time_score * 0.3 +
             quality_score * 0.2 +
             moq_score * 0.1)

    return int(total)

def lambda_handler(event, context):
    """견적 비교 Tool"""

    print(f"Received event: {json.dumps(event, default=str)}")

    parameters = event.get('parameters', [])
    part_id = None
    quantity = 1000

    for param in parameters:
        if param['name'] == 'partId':
            part_id = param['value']
        elif param['name'] == 'quantity':
            try:
                quantity = int(param['value'])
            except:
                quantity = 1000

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
        # 해당 부품 공급사 조회
        response = table.scan(
            FilterExpression='partId = :pid',
            ExpressionAttributeValues={':pid': part_id}
        )

        suppliers = response.get('Items', [])

        if not suppliers:
            return {
                'messageVersion': '1.0',
                'response': {
                    'actionGroup': event['actionGroup'],
                    'apiPath': event['apiPath'],
                    'httpMethod': event['httpMethod'],
                    'httpStatusCode': 404,
                    'responseBody': {
                        'application/json': {
                            'body': json.dumps({'error': f'No suppliers found for {part_id}'})
                        }
                    }
                }
            }

        # 점수 계산
        for supplier in suppliers:
            # Decimal을 float로 변환
            supplier['pricePerUnit'] = float(supplier['pricePerUnit'])
            supplier['minOrderQty'] = int(supplier.get('minOrderQty', 1000))
            supplier['qualityRating'] = float(supplier.get('qualityRating', 4.0))
            supplier['deliverySuccessRate'] = float(supplier.get('deliverySuccessRate', 0.95))

            supplier['score'] = calculate_score(supplier, quantity)
            actual_qty = max(quantity, supplier['minOrderQty'])
            supplier['totalAmount'] = supplier['pricePerUnit'] * actual_qty
            supplier['actualOrderQuantity'] = actual_qty

        # 점수순 정렬
        suppliers.sort(key=lambda x: x['score'], reverse=True)

        result = {
            'quotes': suppliers,
            'recommendedSupplier': suppliers[0]['supplierId'] if suppliers else None,
            'recommendedSupplierName': suppliers[0]['name'] if suppliers else None,
            'recommendedReason': f"가격과 납기의 균형이 가장 좋고, 납기 준수율이 {float(suppliers[0]['deliverySuccessRate'])*100:.0f}%로 높습니다." if suppliers else None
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
