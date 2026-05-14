import boto3
import json

client = boto3.client('bedrock-runtime')

def lambda_handler(event, context):

    # ── Safe way to get prompt ────────────────────────────
    user_input = event.get('prompt', '').strip()

    if not user_input:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'prompt is required'})
        }

    message_prompt = [
        {
            "role": "user",
            "content": [
                {"text": user_input}
            ]
        }
    ]

    system_prompt = [
        {
            "text": "You are a helpful AI assistant. Act as a summaeizer. Summarize the user provided content in 10 lines"
        }
    ]

    request_body = json.dumps({
        "schemaVersion"  : "messages-v1",
        "messages"       : message_prompt,
        "system"         : system_prompt,
        "inferenceConfig": {
            "maxTokens" : 2500,
            "temperature": 0.5,
            "topP"      : 0.9,
            "topK"      : 20
        }
    })

    try:
        # ── Call Bedrock ──────────────────────────────────
        response = client.invoke_model(
            body                    = request_body,
            contentType             = 'application/json',
            accept                  = 'application/json',
            modelId                 = 'amazon.nova-pro-v1:0',
            trace                   = 'ENABLED',
            performanceConfigLatency= 'standard',
        )

        # ── Parse response ────────────────────────────────
        response_dict  = json.loads(response['body'].read())
        final_response = response_dict['output']['message']['content'][0]['text']

        return {
            'statusCode': 200,
            'body'      : json.dumps(final_response)
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body'      : json.dumps({'error': str(e)})
        }
