"""Gemini API를 REST 방식으로 한 번 호출한다. 표준 라이브러리만 쓴다."""
import json
import os
import socket
import urllib.error
import urllib.request

DEFAULT_BASE = "https://generativelanguage.googleapis.com/v1beta"
TIMEOUT = 60
REASONS = {
    400: "요청이 잘못되었거나 API 키가 올바르지 않습니다",
    401: "인증 실패: API 키를 확인하세요",
    403: "권한 없음: API 키의 사용 권한을 확인하세요",
    404: "모델을 찾을 수 없습니다: --model 값을 확인하세요",
    429: "요청 한도를 넘었습니다: 잠시 뒤에 다시 시도하세요",
}


class AIError(Exception):
    pass


def generate(prompt, *, api_key, model, temperature, max_tokens):
    # AI_API_BASE 는 가짜 서버로 검사할 때만 바꾼다
    base = os.environ.get("AI_API_BASE", DEFAULT_BASE).rstrip("/")
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
    }
    request = urllib.request.Request(
        f"{base}/models/{model}:generateContent",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        try:
            detail = json.load(error)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            detail = error.reason
        reason = REASONS.get(error.code, "서버 오류")
        raise AIError(f"HTTP {error.code} {reason} ({str(detail)[:200]})".replace(api_key, "***")) from None
    except (socket.timeout, TimeoutError):
        raise AIError(f"{TIMEOUT}초 안에 응답이 없습니다") from None
    except urllib.error.URLError as error:
        raise AIError(f"네트워크 오류: {error.reason}") from None
    except ValueError:
        raise AIError("응답을 읽을 수 없습니다 (JSON 형식이 아님)") from None

    try:
        candidate = data["candidates"][0]
        parts = candidate.get("content", {}).get("parts", [])
        text = "".join(part.get("text", "") for part in parts).strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        raise AIError("응답에 결과가 없습니다") from None
    if not text:
        finish = candidate.get("finishReason", "알 수 없음")
        hint = " --max-tokens 를 늘려 보세요" if finish == "MAX_TOKENS" else ""
        raise AIError(f"빈 응답입니다 (이유: {finish}).{hint}")
    return text
