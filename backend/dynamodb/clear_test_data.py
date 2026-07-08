import boto3

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# 삭제할 테이블 목록
tables_to_clear = [
    'procurement-orders',
    'procurement-activity-logs',
    'procurement-sessions'
]

print("테스트 데이터 삭제 시작...\n")

for table_name in tables_to_clear:
    try:
        table = dynamodb.Table(table_name)

        # 테이블의 키 스키마 확인
        table_info = table.key_schema
        key_names = [key['AttributeName'] for key in table_info]

        print(f"[*] {table_name} 테이블 처리 중...")

        # 모든 아이템 스캔
        response = table.scan()
        items = response.get('Items', [])

        # 페이지네이션 처리
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        if not items:
            print(f"    OK {table_name}: 삭제할 데이터 없음 (0건)\n")
            continue

        print(f"    발견된 아이템: {len(items)}건")

        # 배치 삭제
        deleted_count = 0
        with table.batch_writer() as batch:
            for item in items:
                # 키만 추출
                key = {key_name: item[key_name] for key_name in key_names}
                batch.delete_item(Key=key)
                deleted_count += 1

        print(f"    OK {table_name}: {deleted_count}건 삭제 완료\n")

    except Exception as e:
        print(f"    ERROR {table_name}: 오류 발생 - {str(e)}\n")

print("=" * 60)
print("테스트 데이터 삭제 완료!")
print("=" * 60)
print("\n[OK] 발주 내역, 활동 로그, 세션 데이터가 모두 삭제되었습니다.")
print("[OK] 사용자 계정은 유지되었습니다.")
print("\n다음 테이블은 그대로 유지됩니다:")
print("  - procurement-users (사용자 계정)")
print("  - procurement-inventory (재고 정보)")
print("  - procurement-suppliers (공급사 정보)")
