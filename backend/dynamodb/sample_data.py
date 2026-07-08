import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# 재고 데이터
inventory_table = dynamodb.Table('procurement-inventory')
inventory_data = [
    {
        'partId': 'ECAP-2516',
        'partName': '세라믹 커패시터 25V 16μF',
        'spec': '0805/X7R/±10%',
        'quantity': 850,
        'safetyStock': 1000,
        'monthlyUsage': 1500,
        'location': '경북 구미 A동 2층',
        'unitPrice': 850
    },
    {
        'partId': 'RES-0805-10K',
        'partName': '칩 저항 10KΩ',
        'spec': '0805/±1%/100mW',
        'quantity': 3200,
        'safetyStock': 2000,
        'monthlyUsage': 2500,
        'location': '경북 구미 A동 2층',
        'unitPrice': 50
    },
    {
        'partId': 'IC-ATmega328P',
        'partName': 'AVR 마이크로컨트롤러',
        'spec': '8-bit/32KB/20MHz',
        'quantity': 150,
        'safetyStock': 200,
        'monthlyUsage': 180,
        'location': '경북 구미 B동 1층',
        'unitPrice': 1500
    },
    {
        'partId': 'LED-5MM-RED',
        'partName': 'LED 5mm 적색',
        'spec': '5mm/2.0V/20mA',
        'quantity': 5000,
        'safetyStock': 3000,
        'monthlyUsage': 4000,
        'location': '경북 구미 A동 3층',
        'unitPrice': 30
    },
    {
        'partId': 'CONN-USB-C',
        'partName': 'USB Type-C 커넥터',
        'spec': 'USB 3.1/24핀',
        'quantity': 800,
        'safetyStock': 1000,
        'monthlyUsage': 900,
        'location': '경북 구미 B동 2층',
        'unitPrice': 350
    }
]

print("재고 데이터 투입 중...")
for item in inventory_data:
    try:
        inventory_table.put_item(Item=item)
        print(f"[OK] {item['partId']} 투입 완료")
    except Exception as e:
        print(f"[FAIL] {item['partId']} 투입 실패: {str(e)}")

# 공급사 데이터
suppliers_table = dynamodb.Table('procurement-suppliers')
supplier_data = [
    # ECAP-2516 공급사 3개
    {
        'supplierId': 'SUP-KR-001',
        'name': '대구전자부품',
        'partId': 'ECAP-2516',
        'leadTimeDays': 5,
        'minOrderQty': 1000,
        'pricePerUnit': 850,
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactEmail': 'sales@daegu-elec.co.kr',
        'contactPhone': '053-123-4567'
    },
    {
        'supplierId': 'SUP-KR-002',
        'name': '포항전자',
        'partId': 'ECAP-2516',
        'leadTimeDays': 7,
        'minOrderQty': 2000,
        'pricePerUnit': 820,
        'qualityRating': Decimal('4.5'),
        'deliverySuccessRate': Decimal('0.95'),
        'contactEmail': 'order@pohang-elec.co.kr',
        'contactPhone': '054-234-5678'
    },
    {
        'supplierId': 'SUP-KR-003',
        'name': '경산부품상사',
        'partId': 'ECAP-2516',
        'leadTimeDays': 3,
        'minOrderQty': 500,
        'pricePerUnit': 900,
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.90'),
        'contactEmail': 'sales@gyeongsan-parts.co.kr',
        'contactPhone': '053-345-6789'
    },
    # IC-ATmega328P 공급사
    {
        'supplierId': 'SUP-KR-004',
        'name': '경산부품상사',
        'partId': 'IC-ATmega328P',
        'leadTimeDays': 3,
        'minOrderQty': 100,
        'pricePerUnit': 1500,
        'qualityRating': Decimal('4.2'),
        'deliverySuccessRate': Decimal('0.90'),
        'contactEmail': 'sales@gyeongsan-parts.co.kr',
        'contactPhone': '053-345-6789'
    },
    {
        'supplierId': 'SUP-KR-005',
        'name': '대구전자부품',
        'partId': 'IC-ATmega328P',
        'leadTimeDays': 5,
        'minOrderQty': 200,
        'pricePerUnit': 1450,
        'qualityRating': Decimal('4.8'),
        'deliverySuccessRate': Decimal('0.98'),
        'contactEmail': 'sales@daegu-elec.co.kr',
        'contactPhone': '053-123-4567'
    }
]

print("\n공급사 데이터 투입 중...")
for item in supplier_data:
    try:
        suppliers_table.put_item(Item=item)
        print(f"[OK] {item['supplierId']} ({item['name']}) 투입 완료")
    except Exception as e:
        print(f"[FAIL] {item['supplierId']} 투입 실패: {str(e)}")

print("\n[OK] 샘플 데이터 투입 완료!")
