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
            "text": "You are an expert Terraform engineer. When given a requirement, generate clean production-ready Terraform code with comments. Include provider block, variables, and follow best practices. Return ONLY Terraform code."
        }
    ]

    request_body = json.dumps({
        "schemaVersion"  : "messages-v1",
        "messages"       : message_prompt,
        "system"         : system_prompt,
        "inferenceConfig": {
            "maxTokens" : 4096,
            "temperature": 0.3,
            "topP"      : 0.9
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
