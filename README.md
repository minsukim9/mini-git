# Mini Git

커밋 그래프, 브랜치, 로그, 경로 탐색, 조상 조회와 검색을 직접 구현한 메모리 기반 CLI 프로젝트입니다.

Git의 핵심 개념을 단순히 흉내 내는 데 그치지 않고, DAG와 위상 정렬, BFS, 병합 정렬, 역색인, 아호-코라식 알고리즘이 하나의 명령 처리 흐름 안에서 어떻게 협력하는지 보여주는 것을 목표로 합니다.

> Python 표준 라이브러리만 사용합니다. 그래프 라이브러리와 내장 정렬 API `sorted()`, `list.sort()`는 사용하지 않습니다.

---

## 핵심 특징

| 영역 | 구현 내용 |
| --- | --- |
| 커밋 저장 | 해시맵과 부모-자식 인접 리스트로 구성한 커밋 DAG |
| 브랜치 | 브랜치별 최신 커밋 참조와 현재 `HEAD` 관리 |
| 기본 로그 | Kahn 알고리즘 기반 부모 우선 위상 정렬 |
| 조건별 로그 | 직접 구현한 안정 병합 정렬로 날짜·작성자 정렬 |
| 경로 탐색 | 무방향 BFS 기반 최단 경로와 사전순 동률 처리 |
| 조상 조회 | 부모 간선을 따라가는 BFS 기반 전체 조상 탐색 |
| 단어 검색 | 해시맵 역색인을 이용한 정확한 토큰 검색 |
| 구문 검색 | 역색인 후보 축소 후 토큰 단위 아호-코라식 검증 |
| 구조 | SOLID 원칙, 의존성 주입, 1파일 1클래스 구성 |
| 검증 | 단위·통합 테스트와 AST 기반 코드 제약 검사 |

## 실행하기

### 요구 환경

- Python 3.10 이상
- 외부 패키지 없음

### CLI 시작

```bash
python3 main.py
```

### 테스트 실행

```bash
python3 -m unittest discover -s tests -p "*Test.py" -v
```

## 빠른 사용 예시

```text
mini-git> INIT "Alice Kim"
Initialized repository.
Current branch: main
Current user: Alice Kim

mini-git> COMMIT "Initial commit"
[main a1b2c3d] Initial commit

mini-git> BRANCH feature
Created branch: feature

mini-git> SWITCH feature
Switched to branch: feature

mini-git> COMMIT "Add login feature"
[feature d4e5f6a] Add login feature

mini-git> SEARCH "add login"
Found 1 commit:

- d4e5f6a: Add login feature (Alice Kim, 2024-01-15 09:00:00)
```

커밋 해시는 실행 시점의 메타데이터로 생성되므로 위 예시와 달라집니다.

## 명령어

명령어 이름은 대소문자를 구분하지 않습니다. 공백이 포함된 이름, 메시지, 검색어는 따옴표로 감싸야 합니다.

| 명령 | 설명 | 예시 |
| --- | --- | --- |
| `INIT <user_name>` | 저장소와 `main` 브랜치를 초기화 | `INIT "Alice Kim"` |
| `BRANCH <branch_name>` | 현재 커밋에서 새 브랜치 생성 | `BRANCH feature` |
| `SWITCH <branch_name>` | 활성 브랜치 전환 | `SWITCH feature` |
| `COMMIT <message>` | 현재 브랜치에 새 커밋 생성 | `COMMIT "Add login"` |
| `LOG` | 부모가 자식보다 먼저 나오는 전체 로그 출력 | `LOG` |
| `LOG --sort-by=date` | 생성 시각 기준 로그 정렬 | `LOG --sort-by=date` |
| `LOG --sort-by=author` | 작성자 기준 로그 정렬 | `LOG --sort-by=author` |
| `PATH <from> <to>` | 두 커밋 사이의 무방향 최단 경로 조회 | `PATH a1b2c3d d4e5f6a` |
| `ANCESTORS <hash>` | 도달 가능한 모든 조상 커밋 조회 | `ANCESTORS d4e5f6a` |
| `SEARCH <keyword>` | 단어 또는 연속 구문 검색 | `SEARCH "add login"` |
| `SEARCH --author=<name>` | 작성자가 정확히 일치하는 커밋 검색 | `SEARCH --author="Alice Kim"` |
| `EXIT`, `QUIT` | CLI 종료 | `EXIT` |

### `--`로 시작하는 값

파서는 명령별로 지원하는 옵션만 옵션으로 해석하며, 바깥쪽 따옴표로 감싼 값은 위치 인자로 유지합니다. 따라서 다음처럼 `--`로 시작하는 커밋 메시지도 정상적으로 사용할 수 있습니다.

```text
mini-git> COMMIT "--fix=login parser"
[main a1b2c3d] --fix=login parser
```

현재 옵션으로 인식되는 조합은 따옴표 밖에서 시작하는 `LOG --sort-by=...`와 `SEARCH --author=...`뿐입니다. 예를 들어 `SEARCH "--author=Alice"`는 작성자 옵션이 아니라 `--author=Alice`라는 검색어입니다.

## 검색 구조

검색은 빠른 후보 조회와 정확한 구문 검증을 분리합니다.

```mermaid
flowchart LR
    Query["검색어 토큰화·소문자화"] --> Index["역색인 포스팅 조회"]
    Index --> Intersection["가장 작은 포스팅 기준 교집합"]
    Intersection --> Matcher["토큰 단위 아호-코라식 검증"]
    Matcher --> Resolve["커밋 해시를 Commit으로 복원"]
```

1. 커밋 생성 시 메시지를 공백 기준 토큰으로 나누고 소문자로 정규화합니다.
2. 각 토큰을 커밋 해시 목록에 연결하는 역색인을 갱신합니다.
3. 다중 단어 검색은 가장 작은 포스팅 목록에서 후보를 먼저 추립니다.
4. 후보 메시지에 대해 토큰 단위 아호-코라식 오토마톤으로 연속 구문을 검증합니다.

문자열 부분 일치가 아니라 토큰 경계를 사용하므로 `SEARCH "foo bar"`는 `foo barista bar`에 일치하지 않습니다.

### 검색 복잡도

`t`는 검색어 토큰 수, `k_min`은 가장 작은 포스팅의 크기, `C`는 후보 메시지 토큰의 총합입니다.

| 작업 | 시간복잡도 |
| --- | --- |
| 단일 단어 검색 | `O(1 + k)` |
| 후보 포스팅 교집합 | `O(k_min × t)` |
| 아호-코라식 오토마톤 구성 | `O(t)` |
| 후보 구문 검증 | `O(C)` |
| 작성자 검색 | `O(1 + k)` |

전체 커밋을 매 검색마다 순회하지 않고, 역색인으로 축소된 후보만 검증합니다.

## 전체 구조

```mermaid
flowchart TD
    Input["사용자 입력"] --> Parser["CommandParser"]
    Parser --> Dispatcher["CommandDispatcher"]
    Dispatcher --> Command["CommandHandler 구현체"]
    Command --> Repository["Repository"]
    Repository --> Graph["CommitGraph"]
    Repository --> Analyzer["CommitGraphAnalyzer"]
    Repository --> Index["InvertedCommitIndex"]
    Index --> Matcher["AhoCorasickMatcher"]
    Repository --> Sorter["MergeSorter"]
    Repository --> Hash["Sha256HashGenerator"]
    Command --> Formatter["OutputFormatter"]
```

- `cli`: 입력 파싱, 출력 포맷팅, REPL 실행
- `command`: 명령별 인자 검증과 유스케이스 호출
- `core`: 저장소 상태, 그래프, 탐색, 정렬, 검색, 해시 구현
- `interface`: 핵심 구현이 의존하는 추상 인터페이스
- `model`: 불변 커밋과 명령 요청·결과 모델
- `exception`: 사용자 입력과 도메인 오류 표현

## 프로젝트 구조

```text
.
├── main.py
├── mini_git/
│   ├── cli/
│   │   ├── CommandParser.py
│   │   ├── MiniGitCLI.py
│   │   └── OutputFormatter.py
│   ├── command/
│   │   ├── InitCommand.py
│   │   ├── BranchCommand.py
│   │   ├── SwitchCommand.py
│   │   ├── CommitCommand.py
│   │   ├── LogCommand.py
│   │   ├── PathCommand.py
│   │   ├── AncestorsCommand.py
│   │   ├── SearchCommand.py
│   │   ├── ExitCommand.py
│   │   └── CommandDispatcher.py
│   ├── core/
│   │   ├── AhoCorasickMatcher.py
│   │   ├── CommitGraph.py
│   │   ├── CommitGraphAnalyzer.py
│   │   ├── InvertedCommitIndex.py
│   │   ├── MergeSorter.py
│   │   ├── Repository.py
│   │   └── Sha256HashGenerator.py
│   ├── interface/
│   ├── model/
│   └── exception/
├── tests/
└── docs/
```

## 설계 원칙

- `Repository`는 구체 구현이 아닌 그래프, 탐색기, 인덱스, 정렬기, 해시 생성기 인터페이스에 의존합니다.
- 명령 추가는 `CommandHandler` 구현체를 등록하는 방식으로 확장합니다.
- `Commit`은 `frozen=True` 데이터 클래스로 변경 불가능하게 유지합니다.
- 그래프는 존재하지 않는 부모, 중복 커밋, 자기 참조를 거부합니다.
- 모든 정렬은 직접 구현한 안정 병합 정렬을 통과합니다.
- 테스트에서 시계와 입출력을 주입해 실행 결과를 결정적으로 검증합니다.

## 문서

| 문서 | 내용 |
| --- | --- |
| [아키텍처](./docs/ARCHITECTURE.md) | 패키지 계층, 클래스 관계, SOLID 적용 |
| [알고리즘](./docs/ALGORITHMS.md) | DAG, 위상 정렬, BFS, 병합 정렬, 검색 복잡도 |
| [시퀀스 다이어그램](./docs/SEQUENCE_DIAGRAMS.md) | 명령별 객체 협력 흐름 |
| [유저 테스트 시나리오](./docs/USER_TEST_SCENARIOS.md) | CLI 정상·예외·경계 사례 점검 절차 |

## 현재 범위

이 프로젝트는 학습용 메모리 저장소입니다. 프로그램을 종료하면 커밋과 브랜치 상태가 사라지며, 실제 파일 변경 추적, 스테이징, 병합 명령, 원격 저장소 기능은 포함하지 않습니다.
