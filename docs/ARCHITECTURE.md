# 아키텍처 및 SOLID 설계 문서

[메인 README로 돌아가기](../README.md) | [시퀀스 다이어그램](./SEQUENCE_DIAGRAMS.md) | [자료구조 및 알고리즘](./ALGORITHMS.md) | [유저 테스트 시나리오](./USER_TEST_SCENARIOS.md)

---

## 1. 설계 원칙 및 코드 컨벤션

Mini Git은 유지보수성과 확장성을 높이기 위해 다음 구조 규칙을 일관되게 적용합니다.

1. **1파일 1클래스 (Java 명명 규칙)**
   - `mini_git/`과 `tests/` 하위의 모든 모듈(`__init__.py` 제외)은 정확히 하나의 최상위 클래스만 정의하며, 파일명과 클래스명이 일치합니다. (예: `CommitGraph.py` 내부에는 `class CommitGraph`만 존재)
2. **내부 클래스(Nested Class) 금지**
   - 모든 클래스는 모듈 최상위 레벨에 독립적으로 배치하여 결합도를 낮추고 재사용성을 확보합니다.
3. **Composition Root 패턴 (`main.py`)**
   - 구체 클래스의 생성과 의존성 주입(DI)을 엔트리 포인트 `main.py`의 `create_app()` 한 곳에 집중시켜, 도메인 계층이 구현 세부사항을 알지 못하도록 분리합니다.
4. **AST 정적 검증**
   - `tests/CodeConstraintsVerificationTest.py`가 전체 소스의 구문 트리(AST)를 검사하여 1파일 1클래스, 내부 클래스 부재, Python 내장 정렬 API(`sorted()`, `list.sort()`) 미사용을 자동으로 검증합니다.

---

## 2. 계층별 패키지 구조

```mermaid
flowchart TD
    Main["main.py (Composition Root)"]
    CLI["cli 패키지 (MiniGitCLI, CommandParser, OutputFormatter)"]
    Cmd["command 패키지 (CommandDispatcher, *Command 9종)"]
    Core["core 패키지 (Repository, CommitGraph, Analyzer, Index, AhoCorasickMatcher, Sorter, HashGenerator)"]
    Iface["interface 패키지 (HashGenerator, Sorter, CommitIndex, GraphStorage, GraphAnalyzer, CommandHandler)"]
    Model["model 패키지 (Commit, CommandRequest, CommandResult)"]
    Exc["exception 패키지 (MiniGitError 및 하위 예외 7종)"]

    Main --> CLI
    Main --> Cmd
    Main --> Core

    CLI --> Cmd
    CLI --> Model
    CLI --> Exc

    Cmd --> Iface
    Cmd --> Core
    Cmd --> CLI
    Cmd --> Model
    Cmd --> Exc

    Core --> Iface
    Core --> Model
    Core --> Exc

    Iface --> Model
```

### 패키지 역할 요약

| 패키지 | 역할 | 포함 클래스 |
| --- | --- | --- |
| `mini_git/model` | 불변 값 객체 및 전송 모델 정의 | `Commit`, `CommandRequest`, `CommandResult` |
| `mini_git/exception` | 표준화된 도메인 예외 계층 | `MiniGitError`, `InvalidArgsError`, `RepositoryNotInitializedError`, `UnknownBranchError`, `BranchAlreadyExistsError`, `UnknownCommitError`, `DuplicateCommitError`, `CycleDetectedError` |
| `mini_git/interface` | 역할별 추상 계약 정의 | `HashGenerator`, `Sorter`, `CommitIndex`, `GraphStorage`, `GraphAnalyzer`, `CommandHandler` |
| `mini_git/core` | 그래프, 탐색, 정렬, 역색인, 구문 검색, 해시, 저장소 구현 | `CommitGraph`, `CommitGraphAnalyzer`, `InvertedCommitIndex`, `AhoCorasickMatcher`, `MergeSorter`, `Sha256HashGenerator`, `Repository` |
| `mini_git/command` | 개별 명령 검증/실행 및 라우팅 | `CommandDispatcher`, `InitCommand`, `BranchCommand`, `SwitchCommand`, `CommitCommand`, `LogCommand`, `PathCommand`, `AncestorsCommand`, `SearchCommand`, `ExitCommand` |
| `mini_git/cli` | 사용자 입력 파싱, 결과 포맷팅, REPL 제어 | `CommandParser`, `OutputFormatter`, `MiniGitCLI` |

---

## 3. 핵심 클래스 관계도

```mermaid
classDiagram
    class MiniGitCLI {
        -CommandParser _parser
        -CommandDispatcher _dispatcher
        +execute_line(raw_line) CommandResult
        +run() None
    }

    class CommandParser {
        +parse(raw_line) CommandRequest
    }

    class CommandDispatcher {
        -dict _handlers
        +register(handler) None
        +dispatch(request) CommandResult
    }

    class CommandHandler {
        <<interface>>
        +name str
        +execute(request) CommandResult
    }

    class OutputFormatter {
        +format_init(branch, user) str
        +format_log(commits, refs, head) str
        +format_path(path) str
        +format_ancestors(hash, ancestors) str
        +format_search_results(commits) str
    }

    class Repository {
        -GraphStorage _graph
        -GraphAnalyzer _analyzer
        -CommitIndex _index
        -HashGenerator _hash_generator
        -Sorter _sorter
        +init(user_name) None
        +create_branch(branch_name) None
        +switch_branch(branch_name) None
        +commit(message) Commit
        +log(sort_by) list~Commit~
        +shortest_path(start, target) list~str~
        +ancestors(commit_hash) list~Commit~
        +search_by_keyword(keyword) list~Commit~
        +search_by_author(author) list~Commit~
    }

    class GraphStorage {
        <<interface>>
        +add_commit(commit) None
        +get_commit(hash) Commit
        +get_children(hash) tuple
        +get_undirected_neighbors(hash) tuple
    }

    class GraphAnalyzer {
        <<interface>>
        +topological_order(graph) list~Commit~
        +shortest_path(graph, start, target) list~str~
        +ancestors(graph, hash) list~Commit~
    }

    class CommitIndex {
        <<interface>>
        +index_commit(commit) None
        +search_by_keyword(query) list~str~
        +search_by_author(author) list~str~
    }

    class HashGenerator {
        <<interface>>
        +generate(msg, author, ts, parents) str
        +reset() None
    }

    class Sorter {
        <<interface>>
        +sort(items, key) list
    }

    MiniGitCLI --> CommandParser
    MiniGitCLI --> CommandDispatcher
    CommandDispatcher o-- CommandHandler
    CommandHandler ..> Repository : 위임
    CommandHandler ..> OutputFormatter : 포맷팅

    Repository --> GraphStorage
    Repository --> GraphAnalyzer
    Repository --> CommitIndex
    Repository --> HashGenerator
    Repository --> Sorter

    CommitGraph ..|> GraphStorage
    CommitGraphAnalyzer ..|> GraphAnalyzer
    CommitGraphAnalyzer --> Sorter
    InvertedCommitIndex ..|> CommitIndex
    InvertedCommitIndex --> AhoCorasickMatcher
    Sha256HashGenerator ..|> HashGenerator
    MergeSorter ..|> Sorter
```

---

## 4. SOLID 원칙 적용 상세

| 원칙 | 적용 방식 | 관련 파일 |
| --- | --- | --- |
| **SRP** (단일 책임 원칙) | 파싱(`CommandParser`), 포맷팅(`OutputFormatter`), 해시 생성(`Sha256HashGenerator`), 정렬(`MergeSorter`), 역색인(`InvertedCommitIndex`), DAG 저장(`CommitGraph`), 그래프 알고리즘(`CommitGraphAnalyzer`), 개별 명령(`*Command`)이 각자 하나의 변경 이유만 가집니다. | `mini_git/core/*`, `mini_git/cli/*`, `mini_git/command/*` |
| **OCP** (개방-폐쇄 원칙) | 새 명령을 추가할 때 `MiniGitCLI`나 `CommandDispatcher`를 수정하지 않고 `CommandHandler` 구현체만 작성해 `main.py`에서 등록하면 됩니다. 정렬/해시/인덱스 알고리즘 역시 기존 코드 수정 없이 교체할 수 있습니다. | `CommandDispatcher.py`, `CommandHandler.py`, `main.py` |
| **LSP** (리스코프 치환 원칙) | `MergeSorter`를 다른 `Sorter` 구현체로, `Sha256HashGenerator`를 카운터 기반 `HashGenerator`로 치환해도 입력 불변성, 유일성, 반환 타입 계약이 깨지지 않습니다. | `mini_git/interface/*`, `mini_git/core/*` |
| **ISP** (인터페이스 분리 원칙) | 저장소 기능을 하나의 거대한 인터페이스로 묶지 않고 `HashGenerator`, `Sorter`, `CommitIndex`, `GraphStorage`, `GraphAnalyzer`, `CommandHandler` 6개의 작은 인터페이스로 분리했습니다. 예: `CommitGraphAnalyzer`는 `Sorter`와 `GraphStorage`만 의존합니다. | `mini_git/interface/*.py` |
| **DIP** (의존관계 역전 원칙) | 상위 모듈(`Repository`, `CommitGraphAnalyzer`, `CommandDispatcher`)이 구체 클래스가 아닌 추상 인터페이스(`ABC`)에 의존하며, 구체 구현체는 `main.py`에서 생성자 주입합니다. 또한 `Repository`의 `clock`과 `MiniGitCLI`의 `input_fn`/`output_fn`도 주입 가능해 테스트가 용이합니다. | `Repository.py`, `CommitGraphAnalyzer.py`, `main.py` |

---

다음 문서: [시퀀스 다이어그램으로 보는 동작 흐름](./SEQUENCE_DIAGRAMS.md)
