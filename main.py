import argparse
from ai_client import AIClient
from git_collector import collect_git_changes
from sanitizer import apply_safe_mode
from validator import (
    format_commit_output,
    format_pr_output,
    print_commit_result,
    print_pr_result,
)

COMMIT_SYSTEM_PROMPT = """당신은 시니어 소프트웨어 엔지니어입니다.
제공된 git status와 git diff를 분석해 한국어 Git 커밋 메시지를 작성하세요.

[필수 규칙]
1. 첫 번째 줄은 반드시 커밋 제목 1줄만 작성합니다. (Conventional Commits 형식: feat/fix/refactor/docs/chore 등 사용)
2. 커밋 제목은 공백 포함 50자 이내를 권장하며, 절대 72자를 넘기지 마세요.
3. 제목 다음 줄은 한 줄 비우고, 본문에 핵심 변경 사항 1~2개 또는 변경된 파일(1~3개)을 '-' 불릿으로 요약하세요.
4. 마크다운 코드블록(```)이나 불필요한 인사말 없이 커밋 메시지 텍스트만 출력하세요."""

PR_SYSTEM_PROMPT = """당신은 시니어 소프트웨어 엔지니어입니다.
제공된 git status와 git diff를 분석해 한국어 Pull Request 초안을 작성하세요.

[필수 규칙]
1. 첫 번째 줄은 PR 제목 1줄만 작성합니다. (80자 이내, 'PR Title:' 같은 접두어 금지)
2. 본문에는 반드시 아래 3개의 마크다운 헤더를 정확히 포함하세요:
## Why
## What
## How to Test
3. 각 섹션 아래에는 반드시 1개 이상의 '-' 불릿 항목을 작성하세요.
4. 마크다운 코드블록(```)이나 불필요한 설명 없이 결과물만 출력하세요."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Git 변경 사항 기반 AI 커밋 메시지 및 PR 초안 자동 생성 CLI 도구"
    )
    subparsers = parser.add_subparsers(dest="command", required=True, help="실행할 명령어 (commit 또는 pr)")

    # 공통 옵션을 부모 파서로 정의
    common_parser = argparse.ArgumentParser(add_help=False)
    common_parser.add_argument(
        "--model",
        type=str,
        default="gemini-3-flash",
        help="사용할 AI 모델명 (기본값: gemini-3-flash)",
    )
    common_parser.add_argument(
        "--temperature",
        type=float,
        default=0.3,
        help="생성 다양성 파라미터 (기본값: 0.3)",
    )
    common_parser.add_argument(
        "--max-tokens",
        type=int,
        default=500,
        help="최대 출력 토큰 수 (기본값: 500)",
    )
    common_parser.add_argument(
        "--safe-mode",
        action="store_true",
        help="민감정보 마스킹 및 diff 전송량 제한(최대 10개 파일, 200줄) 활성화",
    )

    subparsers.add_parser("commit", parents=[common_parser], help="커밋 메시지 자동 생성")
    subparsers.add_parser("pr", parents=[common_parser], help="PR 제목 및 본문 초안 자동 생성")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # 1. Git 변경 사항 수집
    git_data = collect_git_changes()
    print(f"[INFO] 현재 브랜치: {git_data['branch']}")
    print(f"[INFO] Git status 수집 완료: {git_data['file_count']}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {git_data['line_count']}줄")

    status_text = git_data["status"]
    diff_text = git_data["diff"]

    # 2. 안전 모드 적용 (--safe-mode)
    if args.safe_mode:
        status_text, diff_text = apply_safe_mode(status_text, diff_text)
        print("[INFO] 안전 모드(--safe-mode) 적용 완료: 민감정보 마스킹 및 전송량 제한")

    user_prompt = (
        f"[Branch]\n{git_data['branch']}\n\n"
        f"[Git Status]\n{status_text}\n\n"
        f"[Git Diff]\n{diff_text}"
    )

    # 3. AI API 호출 (명령당 1회)
    client = AIClient(
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
    )

    if args.command == "commit":
        raw_response = client.generate(COMMIT_SYSTEM_PROMPT, user_prompt)
        print(f"[DONE] 커밋 메시지 생성 완료 (총 API 호출: {client.call_count}회)")
        final_commit = format_commit_output(raw_response)
        print_commit_result(final_commit)

    elif args.command == "pr":
        raw_response = client.generate(PR_SYSTEM_PROMPT, user_prompt)
        print(f"[DONE] PR 초안 생성 완료 (총 API 호출: {client.call_count}회)")
        pr_title, pr_body = format_pr_output(raw_response)
        print_pr_result(pr_title, pr_body)


if __name__ == "__main__":
    main()