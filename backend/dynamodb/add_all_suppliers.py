import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('procurement-suppliers')

# 나머지 부품들의 공급사 데이터
suppliers = [
    # RES-0805-10K
    {
        'supplierId': 'SUP-KR-001',
        'partId': 'RES-0805-10K',
        'name': '대구전자부품',
        'pricePerUnit': Decimal('50'),
        'leadTimeDays': Decimal('5'),
        'minOrderQty': Decimal('1000'),
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactPhone': '053-123-4567',
        'contactEmail': 'sales@daegu-elec.co.kr'
    },
    {
        'supplierId': 'SUP-KR-003',
        'partId': 'RES-0805-10K',
        'name': '경산부품상사',
        'pricePerUnit': Decimal('55'),
        'leadTimeDays': Decimal('3'),
        'minOrderQty': Decimal('500'),
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.9'),
        'contactPhone': '053-345-6789',
        'contactEmail': 'sales@gyeongsan-parts.co.kr'
    },
    {
        'supplierId': 'SUP-KR-002',
        'partId': 'RES-0805-10K',
        'name': '포항전자',
        'pricePerUnit': Decimal('48'),
        'leadTimeDays': Decimal('7'),
        'minOrderQty': Decimal('2000'),
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactPhone': '054-234-5678',
        'contactEmail': 'order@pohang-elec.co.kr'
    },

    # IC-ATmega328P
    {
        'supplierId': 'SUP-KR-005',
        'partId': 'IC-ATmega328P',
        'name': '대구전자부품',
        'pricePerUnit': Decimal('1500'),
        'leadTimeDays': Decimal('5'),
        'minOrderQty': Decimal('100'),
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactPhone': '053-123-4567',
        'contactEmail': 'sales@daegu-elec.co.kr'
    },
    {
        'supplierId': 'SUP-KR-004',
        'partId': 'IC-ATmega328P',
        'name': '경산부품상사',
        'pricePerUnit': Decimal('1600'),
        'leadTimeDays': Decimal('3'),
        'minOrderQty': Decimal('50'),
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.9'),
        'contactPhone': '053-345-6789',
        'contactEmail': 'sales@gyeongsan-parts.co.kr'
    },
    {
        'supplierId': 'SUP-KR-002',
        'partId': 'IC-ATmega328P',
        'name': '포항전자',
        'pricePerUnit': Decimal('1450'),
        'leadTimeDays': Decimal('7'),
        'minOrderQty': Decimal('200'),
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactPhone': '054-234-5678',
        'contactEmail': 'order@pohang-elec.co.kr'
    },

    # LED-5MM-RED
    {
        'supplierId': 'SUP-KR-001',
        'partId': 'LED-5MM-RED',
        'name': '대구전자부품',
        'pricePerUnit': Decimal('30'),
        'leadTimeDays': Decimal('5'),
        'minOrderQty': Decimal('1000'),
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactPhone': '053-123-4567',
        'contactEmail': 'sales@daegu-elec.co.kr'
    },
    {
        'supplierId': 'SUP-KR-003',
        'partId': 'LED-5MM-RED',
        'name': '경산부품상사',
        'pricePerUnit': Decimal('32'),
        'leadTimeDays': Decimal('3'),
        'minOrderQty': Decimal('500'),
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.9'),
        'contactPhone': '053-345-6789',
        'contactEmail': 'sales@gyeongsan-parts.co.kr'
    },
    {
        'supplierId': 'SUP-KR-002',
        'partId': 'LED-5MM-RED',
        'name': '포항전자',
        'pricePerUnit': Decimal('28'),
        'leadTimeDays': Decimal('7'),
        'minOrderQty': Decimal('2000'),
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactPhone': '054-234-5678',
        'contactEmail': 'order@pohang-elec.co.kr'
    }
]

print("Adding suppliers for remaining parts...")
count = 0
for supplier in suppliers:
    try:
        table.put_item(Item=supplier)
        print(f"OK {supplier['partId']} - {supplier['name']}")
        count += 1
    except Exception as e:
        print(f"ERROR {supplier['partId']} - {supplier['name']}: {str(e)}")

print(f"\nTotal added: {count}/{len(suppliers)}")

# Verify
print("\nVerifying by part:")
for part_id in ['RES-0805-10K', 'IC-ATmega328P', 'LED-5MM-RED']:
    response = table.scan(
        FilterExpression='partId = :pid',
        ExpressionAttributeValues={':pid': part_id}
    )
    print(f"  {part_id}: {response['Count']} suppliers")
