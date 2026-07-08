import boto3
import json
import os

bedrock_agent_runtime = boto3.client(
    'bedrock-agent-runtime',
    region_name='us-east-1'  # Bedrock Agent는 us-east-1
)

AGENT_ID = os.environ.get('AGENT_ID', 'YOUR_AGENT_ID')
AGENT_ALIAS_ID = os.environ.get('AGENT_ALIAS_ID', 'YOUR_ALIAS_ID')

def lambda_handler(event, context):
    """
    사용자 메시지를 받아서 Bedrock Agent에게 전달
    Agent의 응답을 사용자에게 반환
    """

    print(f"Received event: {json.dumps(event)}")

    # API Gateway에서 전달된 메시지
    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})
    except:
        body = event.get('body', {})

    user_message = body.get('message', '')
    session_id = body.get('sessionId', 'default-session')

    if not user_message:
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'Message is required'})
        }

    try:
        # Bedrock Agent 호출
        response = bedrock_agent_runtime.invoke_agent(
            agentId=AGENT_ID,
            agentAliasId=AGENT_ALIAS_ID,
            sessionId=session_id,
            inputText=user_message
        )

        # 스트리밍 응답 수집
        agent_response = ""
        for event_chunk in response.get('completion', []):
            if 'chunk' in event_chunk:
                chunk = event_chunk['chunk']
                if 'bytes' in chunk:
                    agent_response += chunk['bytes'].decode('utf-8')

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type'
            },
            'body': json.dumps({
                'reply': agent_response,
                'sessionId': session_id
            }, ensure_ascii=False)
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
            'body': json.dumps({
                'error': str(e),
                'message': '죄송합니다. 오류가 발생했습니다. 다시 시도해주세요.'
            }, ensure_ascii=False)
        }
