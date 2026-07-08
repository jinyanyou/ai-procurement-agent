import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('procurement-suppliers')

# ECAP-2516 공급사 데이터
suppliers = [
    {
        'supplierId': 'SUP-KR-024',
        'partId': 'ECAP-2516',
        'name': '대구전자부품',
        'pricePerUnit': Decimal('200'),
        'leadTimeDays': Decimal('5'),
        'minOrderQty': Decimal('500'),
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactPhone': '053-123-4567',
        'contactEmail': 'sales@daegu-elec.co.kr'
    },
    {
        'supplierId': 'SUP-KR-025',
        'partId': 'ECAP-2516',
        'name': '경산부품상사',
        'pricePerUnit': Decimal('180'),
        'leadTimeDays': Decimal('3'),
        'minOrderQty': Decimal('300'),
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.9'),
        'contactPhone': '053-345-6789',
        'contactEmail': 'sales@gyeongsan-parts.co.kr'
    },
    {
        'supplierId': 'SUP-KR-026',
        'partId': 'ECAP-2516',
        'name': '포항전자',
        'pricePerUnit': Decimal('190'),
        'leadTimeDays': Decimal('7'),
        'minOrderQty': Decimal('1000'),
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactPhone': '054-234-5678',
        'contactEmail': 'order@pohang-elec.co.kr'
    }
]

print("Adding ECAP-2516 suppliers to DynamoDB...")
count = 0
for supplier in suppliers:
    try:
        table.put_item(Item=supplier)
        print(f"OK {supplier['name']} - {supplier['pricePerUnit']}원")
        count += 1
    except Exception as e:
        print(f"ERROR {supplier['name']}: {str(e)}")

print(f"\nTotal added: {count}/{len(suppliers)}")

# Verify
print("\nVerifying ECAP-2516 suppliers:")
response = table.scan(
    FilterExpression='partId = :pid',
    ExpressionAttributeValues={':pid': 'ECAP-2516'}
)
print(f"ECAP-2516 suppliers in DB: {response['Count']}")
for item in response['Items']:
    print(f"  - {item['name']}: {item['pricePerUnit']}원 (리드타임 {item['leadTimeDays']}일)")
