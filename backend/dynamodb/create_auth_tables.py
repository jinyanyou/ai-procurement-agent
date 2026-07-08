import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# 1. 사용자 테이블 생성
print("사용자 테이블 생성 중...")
try:
    users_table = dynamodb.create_table(
        TableName='procurement-users',
        KeySchema=[
            {'AttributeName': 'userId', 'KeyType': 'HASH'}
        ],
        AttributeDefinitions=[
            {'AttributeName': 'userId', 'AttributeType': 'S'}
        ],
        BillingMode='PAY_PER_REQUEST'
    )
    users_table.wait_until_exists()
    print("✓ procurement-users 테이블 생성 완료")
except dynamodb.meta.client.exceptions.ResourceInUseException:
    print("✓ procurement-users 테이블이 이미 존재합니다")

# 2. 활동 로그 테이블 생성
print("\n활동 로그 테이블 생성 중...")
try:
    logs_table = dynamodb.create_table(
        TableName='procurement-activity-logs',
        KeySchema=[
            {'AttributeName': 'logId', 'KeyType': 'HASH'}
        ],
        AttributeDefinitions=[
            {'AttributeName': 'logId', 'AttributeType': 'S'}
        ],
        BillingMode='PAY_PER_REQUEST'
    )
    logs_table.wait_until_exists()
    print("✓ procurement-activity-logs 테이블 생성 완료")
except dynamodb.meta.client.exceptions.ResourceInUseException:
    print("✓ procurement-activity-logs 테이블이 이미 존재합니다")

# 3. 샘플 사용자 추가
print("\n샘플 사용자 추가 중...")
users_table = dynamodb.Table('procurement-users')

sample_users = [
    {
        'userId': 'user001',
        'username': 'kimteam',
        'password': 'team1234',  # 실제로는 해시해야 함
        'name': '김팀장',
        'role': 'user',
        'department': '구매팀',
        'email': 'kimteam@company.com'
    },
    {
        'userId': 'user002',
        'username': 'leemember',
        'password': 'member1234',
        'name': '이대리',
        'role': 'user',
        'department': '구매팀',
        'email': 'leemember@company.com'
    },
    {
        'userId': 'admin001',
        'username': 'admin',
        'password': 'admin1234',
        'name': '박관리자',
        'role': 'admin',
        'department': '관리팀',
        'email': 'admin@company.com'
    }
]

for user in sample_users:
    try:
        users_table.put_item(Item=user)
        print(f"✓ {user['name']} ({user['username']}) 추가 완료")
    except Exception as e:
        print(f"✗ {user['name']} 추가 실패: {str(e)}")

print("\n" + "=" * 50)
print("테이블 생성 및 샘플 데이터 투입 완료!")
print("=" * 50)
print("\n로그인 계정:")
print("  일반 사용자 1: kimteam / team1234")
print("  일반 사용자 2: leemember / member1234")
print("  관리자: admin / admin1234")
