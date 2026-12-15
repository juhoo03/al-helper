import re


def sanitize_single_line(text: str, max_len: int) -> str:
    """제목을 1줄로 정리하고 최대 글자 수를 초과하면 후처리로 다듬습니다."""
    first_line = ""
    for line in text.splitlines():
        cleaned = line.strip().strip("`\"'")
        if cleaned:
            first_line = cleaned
            break

    if len(first_line) > max_len:
        first_line = first_line[: max_len - 3].rstrip() + "..."
    return first_line


def format_commit_output(raw_text: str) -> str:
    """커밋 메시지 제목(최대 72자, 50자 이내 권장)과 본문 형식을 검증·정리합니다."""
    lines = [line.rstrip() for line in raw_text.strip().splitlines()]
    non_empty = [line for line in lines if line.strip()]
    if not non_empty:
        return "chore: 변경 사항 업데이트"

    title = sanitize_single_line(non_empty[0], max_len=72)

    # 첫 줄 이후 본문 추출
    first_idx = lines.index(non_empty[0])
    body_lines = [line for line in lines[first_idx + 1 :] if line.strip()]

    if body_lines:
        formatted_body = "\n".join(
            line if line.lstrip().startswith("-") else f"- {line.strip()}"
            for line in body_lines
        )
        return f"{title}\n\n{formatted_body}"
    return title


def format_pr_output(raw_text: str) -> tuple[str, str]:
    """PR 제목(최대 80자)과 필수 3개 섹션(Why/What/How to Test)을 검증·보완합니다."""
    lines = [line.rstrip() for line in raw_text.strip().splitlines()]
    title = "feat: 코드 변경 사항 반영"

    # 제목 추출 ("PR Title:" 접두어 제거 포함)
    body_start_idx = 0
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("## "):
            break
        cleaned = re.sub(r"^(?:#+\s*)?(?:PR\s*Title\s*:\s*)?", "", stripped, flags=re.I)
        title = sanitize_single_line(cleaned, max_len=80)
        body_start_idx = idx + 1
        break

    remaining_text = "\n".join(lines[body_start_idx:])

    # 섹션별 내용 파싱
    required_sections = ["Why", "What", "How to Test"]
    sections_content: dict[str, list[str]] = {sec: [] for sec in required_sections}
    current_sec = None

    for line in remaining_text.splitlines():
        stripped = line.strip()
        header_match = re.match(r"^#{1,3}\s*(Why|What|How to Test)\b.*", stripped, flags=re.I)
        if header_match:
            matched_name = header_match.group(1).lower()
            for req in required_sections:
                if req.lower() == matched_name:
                    current_sec = req
                    break
            continue

        if current_sec and stripped:
            bullet = stripped if stripped.startswith("-") else f"- {stripped.lstrip('*• ')}"
            sections_content[current_sec].append(bullet)

    # 누락된 섹션이나 불릿 최소 1개 보장 (후처리 검증)
    default_bullets = {
        "Why": "- 코드 개선 및 기능 반영을 위해 변경 사항을 적용했습니다.",
        "What": "- Git diff 기반 주요 로직 및 파일을 수정했습니다.",
        "How to Test": "- 로컬 환경에서 변경된 기능의 정상 동작을 확인합니다.",
    }

    body_parts = []
    for sec in required_sections:
        bullets = sections_content[sec] or [default_bullets[sec]]
        body_parts.append(f"## {sec}\n" + "\n".join(bullets))

    return title, "\n\n".join(body_parts)


def print_commit_result(commit_msg: str) -> None:
    print("\n" + "=" * 50)
    print("Commit Message")
    print("=" * 50)
    print(commit_msg)
    print("=" * 50 + "\n")


def print_pr_result(pr_title: str, pr_body: str) -> None:
    print("\n" + "=" * 50)
    print("PR Title")
    print("=" * 50)
    print(pr_title)
    print("\n" + "=" * 50)
    print("PR Body")
    print("=" * 50)
    print(pr_body)
    print("=" * 50 + "\n")