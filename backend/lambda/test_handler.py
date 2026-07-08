import json

def lambda_handler(event, context):
    """Simple test handler to verify Cognito integration"""

    print(f"Received event: {json.dumps(event)}")

    try:
        # Extract Cognito claims
        cognito_claims = event.get('requestContext', {}).get('authorizer', {}).get('claims', {})

        # Extract body
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})

        user_message = body.get('message', '')

        # Get user info from Cognito
        user_id = cognito_claims.get('cognito:username', 'unknown')
        user_name = cognito_claims.get('name', 'unknown')
        user_role = cognito_claims.get('custom:role', 'user')
        approval_permission = cognito_claims.get('custom:approvalPermission') == 'true'

        response_data = {
            'success': True,
            'message': f'Hello {user_name}!',
            'receivedMessage': user_message,
            'userInfo': {
                'userId': user_id,
                'name': user_name,
                'role': user_role,
                'approvalPermission': approval_permission
            },
            'cognitoClaims': cognito_claims
        }

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(response_data, ensure_ascii=False)
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)}, ensure_ascii=False)
        }
