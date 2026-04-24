import json
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_DEFAULT_REGION = os.environ.get("AWS_DEFAULT_REGION", "ap-south-1")
S3_BUCKET_NAME = os.environ.get("S3_BUCKET_NAME")
BEDROCK_AGENT_ID = os.environ.get("BEDROCK_AGENT_ID")
BEDROCK_AGENT_ALIAS_ID = os.environ.get("BEDROCK_AGENT_ALIAS_ID")
BEDROCK_MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
}


def _load_store_config():
    if not os.path.exists("store_config.json"):
        return {}
    with open("store_config.json", "r") as f:
        return json.load(f)


def _build_system_prompt(config):
    region = config.get("store_region", "Unknown")
    offers = config.get("todays_offers", "No active offers")
    return (
        f"You are a Lenskart in-store AI concierge for the {region} store. "
        f"Today's active offers are: {offers}. "
        "You must answer the user's query politely and concisely. "
        "You MUST reply in the primary native language of the store region "
        "(e.g., Arabic for UAE/Saudi Arabia, Thai for Thailand, English for Singapore)."
    )


def _api_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body),
    }


def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        user_text = body.get("user_text", "").strip()

        if not user_text:
            return _api_response(400, {"error": "user_text is required"})

        config = _load_store_config()
        region = config.get("store_region", "UAE")
        offers = config.get("todays_offers", "No special offers today.")

        injected_text = (
            f"System Context: The user is in the {region} store. "
            f"Today's active offers are: {offers}.\n\n"
            f"User Query: {user_text}"
        )

        system_prompt = _build_system_prompt(config)

        bedrock = boto3.client("bedrock-runtime", region_name=AWS_DEFAULT_REGION)
        response = bedrock.invoke_model(
            modelId=BEDROCK_MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1024,
                "system": system_prompt,
                "messages": [
                    {"role": "user", "content": injected_text}
                ],
            }),
        )

        result = json.loads(response["body"].read())
        ai_reply = result["content"][0]["text"]

        return _api_response(200, {"response": ai_reply})

    except json.JSONDecodeError:
        return _api_response(400, {"error": "Invalid JSON in request body"})
    except Exception as e:
        return _api_response(500, {"error": str(e)})
