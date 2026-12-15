import json
import os
import sys
import urllib.error
import urllib.request


class AIClient:
    def __init__(self, model: str, temperature: float, max_tokens: int):
        self.api_key = os.environ.get("AI_API_KEY", "").strip()
        if not self.api_key:
            print("[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다.")
            print('예) export AI_API_KEY="YOUR_KEY"')
            sys.exit(1)

        self.base_url = os.environ.get(
            "AI_API_BASE_URL", "https://copa.codyssey.kr/v1/chat/completions"
        ).strip()
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.call_count = 0

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """REST API로 텍스트 생성을 요청하고 결과를 반환합니다."""
        self.call_count += 1
        print(f"[INFO] AI API 요청 중... (누적 호출 횟수: {self.call_count}회, 모델: {self.model})")

        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        req = urllib.request.Request(
            self.base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                body = response.read().decode("utf-8")
                data = json.loads(body)
                return data["choices"][0]["message"]["content"].strip()

        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            if e.code == 401:
                print("[ERROR] API 인증 실패 (401 Unauthorized): AI_API_KEY가 올바른지 확인해주세요.")
            elif e.code == 429:
                print("[ERROR] API 요청 한도 초과 또는 잔액 부족 (429 Too Many Requests).")
            else:
                print(f"[ERROR] AI API HTTP 오류 ({e.code}): {err_body}")
            sys.exit(1)

        except urllib.error.URLError as e:
            print(f"[ERROR] 네트워크 연결 오류: {e.reason}")
            sys.exit(1)

        except (KeyError, IndexError, json.JSONDecodeError) as e:
            print(f"[ERROR] AI API 응답 파싱 실패: {e}")
            sys.exit(1)