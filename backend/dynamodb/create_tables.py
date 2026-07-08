import boto3

dynamodb = boto3.client('dynamodb', region_name='us-east-1')

tables = [
    {
        'TableName': 'procurement-inventory',
        'KeySchema': [{'AttributeName': 'partId', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [{'AttributeName': 'partId', 'AttributeType': 'S'}],
        'BillingMode': 'PAY_PER_REQUEST'
    },
    {
        'TableName': 'procurement-suppliers',
        'KeySchema': [{'AttributeName': 'supplierId', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [{'AttributeName': 'supplierId', 'AttributeType': 'S'}],
        'BillingMode': 'PAY_PER_REQUEST'
    },
    {
        'TableName': 'procurement-orders',
        'KeySchema': [{'AttributeName': 'orderId', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [{'AttributeName': 'orderId', 'AttributeType': 'S'}],
        'BillingMode': 'PAY_PER_REQUEST'
    }
]

for table_config in tables:
    try:
        dynamodb.create_table(**table_config)
        print(f"✓ {table_config['TableName']} 생성 완료")
    except dynamodb.exceptions.ResourceInUseException:
        print(f"- {table_config['TableName']} 이미 존재")
    except Exception as e:
        print(f"✗ {table_config['TableName']} 생성 실패: {str(e)}")
