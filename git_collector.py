import subprocess
import sys


def run_git_command(args: list[str]) -> str:
    """Git 명령어를 실행하고 표준 출력을 반환합니다."""
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        return result.stdout
    except FileNotFoundError:
        print("[ERROR] git이 설치되어 있지 않습니다.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        stderr = e.stderr.strip()
        if "not a git repository" in stderr.lower():
            print("[ERROR] 현재 디렉토리는 Git 저장소가 아닙니다. 프로젝트 루트에서 실행해주세요.")
        else:
            print(f"[ERROR] Git 명령 실행 실패: {stderr}")
        sys.exit(1)


def collect_git_changes() -> dict:
    """git status 및 git diff(staged + unstaged)를 수집합니다."""
    # 루트 디렉토리 여부 확인
    top_level = run_git_command(["rev-parse", "--show-toplevel"]).strip()
    branch = run_git_command(["rev-parse", "--abbrev-ref", "HEAD"]).strip()

    status_output = run_git_command(["status", "--short"]).strip()
    staged_diff = run_git_command(["diff", "--cached"]).strip()
    unstaged_diff = run_git_command(["diff"]).strip()

    combined_diff = ""
    if staged_diff:
        combined_diff += f"=== Staged Changes ===\n{staged_diff}\n\n"
    if unstaged_diff:
        combined_diff += f"=== Unstaged Changes ===\n{unstaged_diff}\n"

    # 추적되지 않은(Untracked) 파일 목록 추출
    untracked_files = [
        line[3:] for line in status_output.splitlines() if line.startswith("?? ")
    ]
    if untracked_files:
        combined_diff += f"\n=== Untracked Files ===\n" + "\n".join(untracked_files)

    if not status_output and not combined_diff.strip():
        print("[INFO] 변경 사항이 없습니다. 메시지를 생성하지 않고 종료합니다.")
        sys.exit(0)

    changed_files = [line.strip() for line in status_output.splitlines() if line.strip()]
    diff_lines = len(combined_diff.splitlines())

    return {
        "root": top_level,
        "branch": branch,
        "status": status_output,
        "diff": combined_diff.strip(),
        "file_count": len(changed_files),
        "line_count": diff_lines,
    }