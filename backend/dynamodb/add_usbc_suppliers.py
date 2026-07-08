import boto3
import json
from decimal import Decimal

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('procurement-suppliers')

# CONN-USB-C 공급사 데이터
suppliers = [
    {
        'supplierId': 'SUP-KR-001',
        'partId': 'CONN-USB-C',
        'name': '대구전자부품',
        'pricePerUnit': Decimal('350'),
        'leadTimeDays': Decimal('5'),
        'minOrderQty': Decimal('500'),
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactPhone': '053-123-4567',
        'contactEmail': 'sales@daegu-elec.co.kr'
    },
    {
        'supplierId': 'SUP-KR-003',
        'partId': 'CONN-USB-C',
        'name': '경산부품상사',
        'pricePerUnit': Decimal('380'),
        'leadTimeDays': Decimal('3'),
        'minOrderQty': Decimal('300'),
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.9'),
        'contactPhone': '053-345-6789',
        'contactEmail': 'sales@gyeongsan-parts.co.kr'
    },
    {
        'supplierId': 'SUP-KR-002',
        'partId': 'CONN-USB-C',
        'name': '포항전자',
        'pricePerUnit': Decimal('320'),
        'leadTimeDays': Decimal('7'),
        'minOrderQty': Decimal('1000'),
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactPhone': '054-234-5678',
        'contactEmail': 'order@pohang-elec.co.kr'
    }
]

print("Adding CONN-USB-C suppliers...")
for supplier in suppliers:
    try:
        table.put_item(Item=supplier)
        print(f"OK Added {supplier['name']} - {supplier['pricePerUnit']}")
    except Exception as e:
        print(f"ERROR adding {supplier['name']}: {str(e)}")

print("\nVerifying data...")
response = table.scan(
    FilterExpression='partId = :pid',
    ExpressionAttributeValues={':pid': 'CONN-USB-C'}
)
print(f"Total CONN-USB-C suppliers: {response['Count']}")
for item in response['Items']:
    print(f"  - {item['name']}: {item['pricePerUnit']}")
