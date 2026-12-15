# AI Git Commit & PR Helper

`git status`와 `git diff` 결과를 수집하여 일관된 형식의 **커밋 메시지**와 **Pull Request(PR) 초안**을 터미널에 자동 생성해 주는 Python CLI 도구입니다.

---

## 1. 프로젝트 구조 및 모듈 분리 설계

단일 파일이 아닌 역할별 모듈로 책임을 분리하여 유지보수성과 확장성을 높였습니다.

```text
AI.GIT.HELPER/
├── main.py             # CLI 인자 파싱, 프롬프트 정의 및 전체 실행 흐름 제어
├── git_collector.py    # git status, git diff 수집 및 변경 없음 예외 처리
├── sanitizer.py        # --safe-mode 민감정보 마스킹 및 diff 전송량 제한
├── ai_client.py        # AI REST API 통신, 인증/네트워크 예외 처리 및 호출 횟수 로깅
├── validator.py        # 커밋/PR 길이 및 필수 섹션 후처리 검증, 터미널 출력 포맷팅
└── README.md           # 사용 가이드 및 설계/운영 설명 문서
```

* **Git 수집(`git_collector.py`)과 AI 호출(`ai_client.py`) 분리**: Git 변경 사항이 없거나 저장소가 아닐 경우 AI API를 호출하기 전에 조기 종료하여 불필요한 토큰 비용 발생을 차단합니다. 또한 추후 Git 외의 입력 소스나 다른 AI 모델 백엔드로 교체하기 쉽도록 독립시켰습니다.
* **프롬프트 구성(`main.py`)과 출력 포맷팅(`validator.py`) 분리**: 프롬프트로 1차 생성 형식을 유도하되, LLM 응답의 불확실성을 보완하기 위해 `validator.py`에서 제목 글자 수 및 PR 필수 섹션을 독립적으로 검증·후처리합니다.

---

## 2. 설치 및 환경변수(API Key) 설정

### 실행 환경
* **Python 3.10 이상** 및 **Git** 설치 환경
* 외부 라이브러리 의존성 없이 Python 표준 라이브러리(`urllib`, `subprocess`, `argparse`, `re`, `json`, `os`)만으로 동작합니다.

### 환경변수 설정
보안을 위해 API Key는 코드에 하드코딩하지 않고 환경변수로만 관리합니다.

**macOS / Linux**
```bash
export AI_API_KEY="YOUR_API_KEY"
# (선택) 기본값은 코디세이 API 엔드포인트이며, 변경이 필요할 경우 아래 변수 설정
export AI_API_BASE_URL="[https://copa.codyssey.kr/v1/chat/completions](https://copa.codyssey.kr/v1/chat/completions)"
```

**Windows (PowerShell)**
```powershell
$env:AI_API_KEY="YOUR_API_KEY"
```

---

## 3. 사용 예시 및 CLI 옵션

반드시 **Git이 초기화된 프로젝트의 루트 디렉토리**에서 실행해야 합니다.

### 기본 실행
```bash
# 커밋 메시지 자동 생성
python main.py commit

# PR 제목 및 본문 초안 자동 생성
python main.py pr
```

### 파라미터 및 안전 모드 옵션 활용
실험 용이성과 결과 재현성을 위해 주요 AI 파라미터를 CLI 옵션으로 설계했습니다.

```bash
# 보수적인 요약과 짧은 출력, 민감정보 보호(--safe-mode) 적용
python main.py commit --safe-mode --temperature 0.2 --max-tokens 300

# PR 초안 생성 시 상세 설명을 위해 토큰 한도 상향
python main.py pr --safe-mode --model gemini-3-flash --temperature 0.3 --max-tokens 600
```

| 옵션 | 설명 | 기본값 |
| :--- | :--- | :--- |
| `--model` | 사용할 AI 모델명 | `gemini-3-flash` |
| `--temperature` | 응답의 일관성/다양성 제어 (`0.0` ~ `1.0`) | `0.3` |
| `--max-tokens` | 생성할 최대 응답 토큰 수 | `500` |
| `--safe-mode` | 민감정보 마스킹 및 diff 전송량 제한 활성화 | 비활성화 |

---

## 4. 실제 출력 예시

### 커밋 메시지 생성 (`python main.py commit`)
```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 2개 파일 변경 감지
[INFO] Git diff 수집 완료: 45줄
[INFO] AI API 요청 중... (누적 호출 횟수: 1회, 모델: gemini-3-flash)
[DONE] 커밋 메시지 생성 완료 (총 API 호출: 1회)

==================================================
Commit Message
==================================================
feat: 코디세이 API 기본 엔드포인트 및 모델 설정 반영

- ai_client.py 기본 호출 URL을 copa.codyssey.kr로 변경
- main.py 기본 모델을 gemini-3-flash로 설정
==================================================
```

### PR 초안 생성 (`python main.py pr`)
```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 2개 파일 변경 감지
[INFO] Git diff 수집 완료: 45줄
[INFO] AI API 요청 중... (누적 호출 횟수: 1회, 모델: gemini-3-flash)
[DONE] PR 초안 생성 완료 (총 API 호출: 1회)

==================================================
PR Title
==================================================
feat: AI 기반 커밋 메시지 및 PR 초안 자동 생성 CLI 구현

==================================================
PR Body
==================================================
## Why
- Git 변경 사항을 분석해 일관된 규칙의 커밋 메시지와 PR 문서를 빠르게 작성하기 위해 구현했습니다.

## What
- git status, git diff 수집 및 변경 없음 예외 처리 구현
- AI REST API 연동 및 CLI 옵션(--model, --temperature, --max-tokens) 지원
- 커밋 제목 72자 제한 및 PR 필수 섹션(Why/What/How to Test) 검증 로직 추가

## How to Test
- export AI_API_KEY="YOUR_KEY" 설정 후 변경 사항이 있는 Git 루트에서 python main.py pr 실행
- 출력된 PR 본문에 Why, What, How to Test 섹션과 불릿 항목이 포함되는지 확인
==================================================
```

---

## 5. 설계 원리 및 운영·보안 가이드

### 1) 파라미터 및 프롬프트 설계 기준
* **`temperature` (기본값 `0.3`)**: 값을 낮추면(`0.1~0.3`) 코드 변경 사실에 기반한 일관되고 정확한 요약이 생성되며, 값을 높이면(`0.7~1.0`) 표현이 다양해지지만 지정된 템플릿이나 제목 길이 규칙을 벗어날 가능성이 커집니다.
* **`max_tokens` (기본값 `500`)**: 커밋 제목(72자 이내)과 요약 불릿, 또는 PR 3개 섹션(`Why`/`What`/`How to Test`)이 중간에 잘리지 않으면서도 불필요하게 장황해지지 않는 적정 길이로 설정했습니다.
* **프롬프트 컨텍스트 구성**: 현재 브랜치명, 변경 파일 목록(`git status`), 실제 코드 변경분(`git diff`)과 함께 출력 형식 제약 조건을 시스템 프롬프트에 명시해 목적에 맞는 요약을 유도합니다.
* **후처리 방식 선택 이유**: 규칙 위반 시 AI를 재호출(재생성)하면 추가 토큰 비용과 응답 지연이 발생하므로, 1회 호출 결과를 `validator.py`에서 즉시 검증·정리하는 **후처리 방식**을 채택해 비용 효율성과 출력 안정성을 동시에 확보했습니다.

### 2) 예외 처리 방식 (`ai_client.py`, `git_collector.py`)
* `AI_API_KEY` 미설정 시 API 요청 전에 즉시 안내 메시지와 함께 종료(`sys.exit(1)`)합니다.
* HTTP 상태 코드(`401` 인증 실패, `429` 한도 초과 등)와 `URLError`(네트워크 단절/DNS 오류)를 세분화하여 사용자가 원인을 바로 파악하고 조치할 수 있도록 구현했습니다.

### 3) 보안(`--safe-mode`) 및 비용 관리 정책
* **민감정보 유출 방지**: 테스트 중 `.env` 파일이나 설정 코드에 하드코딩된 API Key(`sk-...`, `AKIA...`, `ghp_...`), 비밀번호, 이메일 주소가 `git diff`에 포함될 수 있습니다. `--safe-mode`를 사용하면 정규표현식으로 해당 패턴을 `[REDACTED_...]`로 마스킹하고, 전송량을 **최대 10개 파일, 200줄**로 제한하여 외부 유출과 과도한 토큰 소모를 방지합니다.
* **호출 횟수 제한**: `commit` 및 `pr` 실행당 API 호출을 **1회**로 제한하고 로그에 호출 횟수를 출력합니다.
* **사용자 검토 필수**: AI는 코드의 비즈니스 맥락이나 작업 의도를 오해하거나 환각(Hallucination)을 일으킬 수 있으므로, 출력된 텍스트는 최종 정답이 아닌 초안으로 활용하고 사용자가 검토한 뒤 직접 반영해야 합니다.

### 4) 향후 팀 프로젝트 적용 시 개선 우선순위
1. **팀 커밋/PR 컨벤션 설정 파일(`.ai-gitgen.yml`) 지원**: 팀마다 다른 커밋 prefix(`feat`, `fix`, `hotfix`)나 이슈 번호 자동 태그 규칙을 외부 설정으로 분리하여 협업 일관성을 높이는 것이 가장 시급합니다.
2. **Staged(`git diff --cached`) 전용 모드 및 클립보드 자동 복사**: 커밋 직전 스테이징된 변경분만 정확히 요약하고 생성 결과를 클립보드에 바로 복사하면 실무 개발 흐름에서의 편의성이 크게 향상됩니다.
