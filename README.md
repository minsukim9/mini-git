# Mini Git

Git의 핵심 내부 구조인 **커밋 DAG(방향성 비순환 그래프)**, **위상 정렬**, **그래프 탐색(BFS)**, **직접 구현한 병합 정렬(Merge Sort)**, **역색인(Inverted Index)** 을 Python 표준 라이브러리만으로 구현한 CLI 기반 Mini Git 프로그램입니다.

전체 코드는 **SOLID 원칙**과 **1파일 1클래스(Java 스타일 명명 규칙)** 를 준수하며, 내부 클래스 없이 구성되어 있습니다.

---

## 문서 목차

주제별로 문서를 분리해 구성했습니다. 필요한 영역으로 바로 이동할 수 있습니다.

| 문서 | 설명 |
| --- | --- |
| [아키텍처 및 SOLID 설계](./docs/ARCHITECTURE.md) | 패키지 계층도, 클래스 다이어그램, 1파일 1클래스 규칙, SOLID 5원칙 적용 상세 |
| [시퀀스 다이어그램](./docs/SEQUENCE_DIAGRAMS.md) | REPL 파이프라인, 초기화/커밋/역색인, 브랜치 분기, 위상 정렬/커스텀 정렬, 최단 경로/조상 탐색, 검색 실행 흐름 |
| [자료구조 및 알고리즘](./docs/ALGORITHMS.md) | DAG 불변식, Kahn 위상 정렬, 무방향 BFS 사전순 최소 경로 증명, Merge Sort 복잡도/안정성, 역색인 vs 전체 순회 비교 |
| [유저 테스트 시나리오](./docs/USER_TEST_SCENARIOS.md) | 실제 사용자가 CLI를 따라 실행하며 정상/예외/경계 케이스를 검증하는 6단계 QA 가이드 |

---

## 빠른 시작

- **실행 환경**: Python 3.10 이상
- **외부 의존성**: 없음 (그래프 라이브러리 및 Python 내장 정렬 API `sorted()`, `list.sort()` 미사용)

```bash
# 1. Mini Git CLI 실행
python3 main.py

# 2. 단위/통합 및 제약조건(AST) 테스트 실행
python3 -m unittest discover -s tests -p "*Test.py" -v
```

---

## 지원 명령어 요약

- 모든 명령어는 **대소문자를 구분하지 않습니다** (`INIT`, `init` 동일).
- 공백이 포함된 사용자명, 커밋 메시지, 검색어는 따옴표로 감쌉니다.
- `exit` 또는 `quit`으로 REPL을 종료합니다.

| 명령어 | 기능 | 사용 예시 |
| --- | --- | --- |
| `INIT <user_name>` | 저장소 초기화, `main` 브랜치 및 `HEAD`/작성자 설정 | `INIT "Alice"` |
| `BRANCH <branch_name>` | 현재 `HEAD` 커밋을 가리키는 새 브랜치 생성 | `BRANCH feature` |
| `SWITCH <branch_name>` | `HEAD`를 지정한 브랜치로 전환 | `SWITCH feature` |
| `COMMIT <message>` | 현재 `HEAD`를 부모로 커밋 생성 및 역색인 갱신 | `COMMIT "Add login feature"` |
| `LOG` | 부모 커밋이 자식보다 먼저 출력되는 위상 정렬 로그 | `LOG` |
| `LOG --sort-by=date\|author` | 직접 구현한 `MergeSorter` 기준 정렬 로그 | `LOG --sort-by=author` |
| `PATH <commit1> <commit2>` | 무방향 최단 경로 출력 (동률 시 사전순 최소, 없으면 `No path`) | `PATH a1b2c3d g7h8i90` |
| `ANCESTORS <commit_hash>` | 도달 가능한 모든 조상 커밋 출력 | `ANCESTORS g7h8i90` |
| `SEARCH <keyword>` | 역색인 기반 커밋 메시지 키워드 검색 | `SEARCH "login"` |
| `SEARCH --author=<name>` | 역색인 기반 작성자 커밋 검색 | `SEARCH --author="Alice"` |
| `EXIT` / `QUIT` | 프로그램 종료 | `exit` |

---

## 전체 실행 흐름 개요

```mermaid
flowchart LR
    Input["사용자 입력 (mini-git>)"] --> Parser["CommandParser"]
    Parser --> Dispatcher["CommandDispatcher"]
    Dispatcher --> Handler["CommandHandler 구현체"]
    Handler --> Repo["Repository"]
    Repo --> Core["Graph / Analyzer / Index / Sorter / HashGenerator"]
    Handler --> Formatter["OutputFormatter"]
    Formatter --> Output["CLI 출력"]
```

각 명령어별 객체 간 상세 상호작용은 [시퀀스 다이어그램 문서](./docs/SEQUENCE_DIAGRAMS.md)에서 확인할 수 있습니다.

---

## 디렉터리 구조

모든 클래스 파일은 `ClassName.py` 형식으로 파일명과 클래스명을 1:1 일치시켰습니다.

```text
.
├── main.py                                     # 엔트리 포인트 및 의존성 조립(Composition Root)
├── README.md                                   # 프로젝트 개요 및 문서 인덱스
├── docs/
│   ├── ARCHITECTURE.md                         # 아키텍처 및 SOLID 원칙 설계
│   ├── SEQUENCE_DIAGRAMS.md                    # 주요 기능별 시퀀스 다이어그램
│   ├── ALGORITHMS.md                           # 핵심 자료구조 및 알고리즘 분석
│   └── USER_TEST_SCENARIOS.md                  # 수동 유저 테스트(QA) 시나리오
├── mini_git/
│   ├── model/
│   │   ├── Commit.py
│   │   ├── CommandRequest.py
│   │   └── CommandResult.py
│   ├── exception/
│   │   ├── MiniGitError.py
│   │   ├── InvalidArgsError.py
│   │   ├── RepositoryNotInitializedError.py
│   │   ├── UnknownBranchError.py
│   │   ├── BranchAlreadyExistsError.py
│   │   ├── UnknownCommitError.py
│   │   ├── DuplicateCommitError.py
│   │   └── CycleDetectedError.py
│   ├── interface/
│   │   ├── HashGenerator.py
│   │   ├── Sorter.py
│   │   ├── CommitIndex.py
│   │   ├── GraphStorage.py
│   │   ├── GraphAnalyzer.py
│   │   └── CommandHandler.py
│   ├── core/
│   │   ├── Sha256HashGenerator.py
│   │   ├── MergeSorter.py
│   │   ├── InvertedCommitIndex.py
│   │   ├── CommitGraph.py
│   │   ├── CommitGraphAnalyzer.py
│   │   └── Repository.py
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
│   └── cli/
│       ├── CommandParser.py
│       ├── OutputFormatter.py
│       └── MiniGitCLI.py
└── tests/
    ├── FakeClock.py
    ├── MergeSorterTest.py
    ├── Sha256HashGeneratorTest.py
    ├── InvertedCommitIndexTest.py
    ├── CommitGraphAnalyzerTest.py
    ├── RepositoryAndCLIIntegrationTest.py
    └── CodeConstraintsVerificationTest.py
```
