# lambda/index.py
import json
import os
import boto3
import re  # 正規表現モジュールをインポート
import urllib.error
import urllib.request
from botocore.config import Config


# Lambda コンテキストからリージョンを抽出する関数
def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"  # デフォルト値

MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")
GEMINI_REQUEST_TIMEOUT_SECONDS = 20
gemini_api_key = None

# 1 回のリクエストで受け付ける量の上限
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


class GeminiAPIError(Exception):
    pass


def get_gemini_api_key(region):
    global gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not configured")

        secrets_manager = boto3.client(
            "secretsmanager",
            region_name=region,
            config=Config(
                connect_timeout=2,
                read_timeout=3,
                retries={"mode": "standard", "max_attempts": 1}
            )
        )
        secret = secrets_manager.get_secret_value(
            SecretId=GEMINI_API_KEY_SECRET_ARN
        ).get("SecretString")
        if not isinstance(secret, str) or not secret:
            raise RuntimeError("Gemini API key secret is empty or invalid")
        gemini_api_key = secret
    return gemini_api_key


def invoke_gemini(api_key, messages):
    contents = [
        {
            "role": "model" if msg["role"] == "assistant" else "user",
            "parts": [{"text": msg["content"]}]
        }
        for msg in messages
    ]
    request_payload = {
        "contents": contents,
        "generationConfig": {
            "maxOutputTokens": 512,
            "temperature": 0.7,
            "topP": 0.9
        }
    }
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent",
        data=json.dumps(request_payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
                request, timeout=GEMINI_REQUEST_TIMEOUT_SECONDS) as response:
            response_payload = json.loads(response.read())
    except urllib.error.HTTPError as error:
        raise GeminiAPIError(
            f"Gemini API returned HTTP {error.code}"
        ) from None
    except TimeoutError:
        raise GeminiAPIError("Gemini API request timed out") from None
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise GeminiAPIError("Gemini API request timed out") from None
        raise GeminiAPIError("Gemini API connection failed") from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise GeminiAPIError("Gemini API returned invalid JSON") from None

    if not isinstance(response_payload, dict):
        raise GeminiAPIError("Gemini API returned an invalid response")
    candidates = response_payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise GeminiAPIError("Gemini API response contains no candidates")
    if not isinstance(candidates[0], dict):
        raise GeminiAPIError("Gemini API response contains no answer")
    content = candidates[0].get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list) or not parts or not isinstance(parts[0], dict):
        raise GeminiAPIError("Gemini API response contains no answer")
    assistant_response = parts[0].get("text")
    if not isinstance(assistant_response, str) or not assistant_response.strip():
        raise GeminiAPIError("Gemini API response contains no answer")

    usage_metadata = response_payload.get("usageMetadata")
    if isinstance(usage_metadata, dict):
        print("Gemini token usage:", json.dumps({
            "promptTokenCount": usage_metadata.get("promptTokenCount"),
            "candidatesTokenCount": usage_metadata.get("candidatesTokenCount"),
            "totalTokenCount": usage_metadata.get("totalTokenCount")
        }))

    return assistant_response


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        # event には、ログインのトークン（Authorization ヘッダー）やメールアドレスが
        # 含まれるため、ログにはそのまま書かない

        # リクエストボディの解析
        message, conversation_history = parse_request(event)

        print("Using model:", MODEL_ID)

        # 会話履歴を使用
        messages = conversation_history.copy()

        # ユーザーメッセージを追加
        messages.append({
            "role": "user",
            "content": message
        })

        api_key = get_gemini_api_key(
            extract_region_from_arn(context.invoked_function_arn)
        )
        assistant_response = invoke_gemini(api_key, messages)

        # アシスタントの応答を会話履歴に追加
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # 成功レスポンスの返却
        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except GeminiAPIError as error:
        print("Gemini API error:", str(error))
        return make_response(502, {
            "success": False,
            "error": "The language model could not generate a response"
        })

    except Exception as error:
        # 例外の詳細にシークレットやリクエスト情報が含まれないよう、型だけ記録する
        print("Error type:", type(error).__name__)
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })
