import re

MAX_FILES_LIMIT = 10
MAX_LINES_LIMIT = 200

SENSITIVE_PATTERNS = [
    # OpenAI / Anthropic / 일반 sk- 계열 API 키
    (re.compile(r"\bsk-[A-Za-z0-9\-_]{16,}\b"), "[REDACTED_API_KEY]"),
    # AWS Access Key ID
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    # GitHub Personal Access Token
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    # Bearer 토큰
    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1[REDACTED_TOKEN]"),
    # 환경변수 / 설정 값 형태의 비밀키 (API_KEY, SECRET, PASSWORD, TOKEN 등)
    (
        re.compile(
            r'(?i)((?:api[_-]?key|secret|password|passwd|token|auth)\s*[:=]\s*["\']?)([^\s"\'\n]{6,})(["\']?)'
        ),
        r"\1[REDACTED_SECRET]\3",
    ),
    # 이메일 주소
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]


def apply_safe_mode(status_text: str, diff_text: str) -> tuple[str, str]:
    """민감정보 마스킹 및 전송 파일/줄 수 제한을 적용합니다."""
    # 1. 파일 개수 제한 (최대 10개)
    status_lines = status_text.splitlines()
    if len(status_lines) > MAX_FILES_LIMIT:
        truncated_count = len(status_lines) - MAX_FILES_LIMIT
        status_text = (
            "\n".join(status_lines[:MAX_FILES_LIMIT])
            + f"\n... (안전 모드: 외 {truncated_count}개 파일 생략됨)"
        )

    # 2. Diff 줄 수 제한 (최대 200줄)
    diff_lines = diff_text.splitlines()
    if len(diff_lines) > MAX_LINES_LIMIT:
        diff_text = (
            "\n".join(diff_lines[:MAX_LINES_LIMIT])
            + f"\n... (안전 모드: 전체 {len(diff_lines)}줄 중 상위 {MAX_LINES_LIMIT}줄만 전송됨)"
        )

    # 3. 민감정보 패턴 마스킹
    masked_status = status_text
    masked_diff = diff_text
    for pattern, replacement in SENSITIVE_PATTERNS:
        masked_status = pattern.sub(replacement, masked_status)
        masked_diff = pattern.sub(replacement, masked_diff)

    return masked_status, masked_diff