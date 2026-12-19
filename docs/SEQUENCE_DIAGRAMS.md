# 시퀀스 다이어그램으로 보는 동작 흐름

[메인 README로 돌아가기](../README.md) | [아키텍처 및 SOLID 설계](./ARCHITECTURE.md) | [자료구조 및 알고리즘](./ALGORITHMS.md) | [유저 테스트 시나리오](./USER_TEST_SCENARIOS.md)

---

이 문서는 사용자가 `mini-git> ` 프롬프트에 명령을 입력한 순간부터 내부 객체들이 협력하여 결과를 출력하기까지의 실행 흐름을 시퀀스 다이어그램으로 상세히 설명합니다.

## 1. REPL 명령 처리 공통 파이프라인

모든 명령은 `MiniGitCLI -> CommandParser -> CommandDispatcher -> CommandHandler` 순서로 처리됩니다. 도메인 예외(`MiniGitError`)가 발생하면 `MiniGitCLI`가 이를 포착해 표준 에러 문자열로 출력하고 REPL을 계속 유지합니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant CLI as MiniGitCLI
    participant Parser as CommandParser
    participant Dispatcher as CommandDispatcher
    participant Handler as CommandHandler
    participant Formatter as OutputFormatter

    loop exit 또는 quit 전까지 반복
        User->>CLI: 명령 한 줄 입력
        CLI->>Parser: parse(raw_line)
        alt 빈 입력(공백만 존재)
            Parser-->>CLI: None
            CLI-->>User: 다음 프롬프트 대기
        else 따옴표 미종결 또는 잘못된 옵션
            Parser-->>CLI: InvalidArgsError 발생
            CLI-->>User: "Invalid args: ..." 출력
        else 정상 파싱
            Parser-->>CLI: CommandRequest(name, args, options)
            CLI->>Dispatcher: dispatch(request)
            alt 등록되지 않은 명령어
                Dispatcher-->>CLI: InvalidArgsError("Unknown command")
                CLI-->>User: 에러 메시지 출력
            else 등록된 명령어
                Dispatcher->>Handler: execute(request)
                Handler->>Formatter: 도메인 결과 포맷팅 요청
                Formatter-->>Handler: 출력 문자열 반환
                Handler-->>Dispatcher: CommandResult(output, should_exit)
                Dispatcher-->>CLI: CommandResult 반환
                CLI-->>User: output 출력
            end
        end
    end
```

---

## 2. 저장소 초기화 및 커밋 생성 (`INIT` -> `COMMIT`)

`INIT`은 그래프, 역색인, 해시 생성기 상태를 모두 초기화하고 `main` 브랜치와 `HEAD`를 설정합니다. 이후 `COMMIT`이 호출되면 고유 해시 발급, DAG 불변식 검증 후 삽입, 키워드/작성자 역색인 갱신, 브랜치 포인터 이동이 순서대로 수행됩니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant CLI as MiniGitCLI
    participant InitCmd as InitCommand
    participant CommitCmd as CommitCommand
    participant Repo as Repository
    participant HashGen as Sha256HashGenerator
    participant Graph as CommitGraph
    participant Index as InvertedCommitIndex
    participant Formatter as OutputFormatter

    User->>CLI: INIT "Alice"
    CLI->>InitCmd: execute(request)
    InitCmd->>Repo: init("Alice")
    Repo->>Graph: clear()
    Repo->>Index: clear()
    Repo->>HashGen: reset()
    Note over Repo: branches={"main": None}<br/>HEAD="main", author="Alice"
    InitCmd->>Formatter: format_init("main", "Alice")
    Formatter-->>InitCmd: 초기화 결과 문자열
    InitCmd-->>CLI: CommandResult
    CLI-->>User: Initialized repository...

    User->>CLI: COMMIT "Add login feature"
    CLI->>CommitCmd: execute(request)
    CommitCmd->>Repo: commit("Add login feature")
    Note over Repo: 현재 HEAD 커밋을 parents 튜플로 구성
    Repo->>HashGen: generate(message, author, timestamp, parents)
    HashGen-->>Repo: 유일 해시 (예: d4e5f6a)
    Note over Repo: 불변 Commit 객체 생성
    Repo->>Graph: add_commit(new_commit)
    Note over Graph: 중복 해시 검사 + 부모 존재 검증 후<br/>_commits 및 _children 갱신
    Repo->>Index: index_commit(new_commit)
    Note over Index: split/lower 토큰을 _keyword_index에 등록<br/>작성자를 _author_index에 등록
    Note over Repo: branches[HEAD] = d4e5f6a
    Repo-->>CommitCmd: Commit 반환
    CommitCmd->>Formatter: format_commit_created("main", commit)
    Formatter-->>CommitCmd: "[main d4e5f6a] Add login feature"
    CommitCmd-->>CLI: CommandResult
    CLI-->>User: [main d4e5f6a] Add login feature
```

---

## 3. 브랜치 분기 및 전환 (`BRANCH` -> `SWITCH` -> `COMMIT`)

브랜치는 특정 커밋 해시를 가리키는 경량 포인터(`dict[str, str | None]`)로 동작합니다. `BRANCH`는 현재 `HEAD`가 가리키는 커밋을 새 브랜치 이름으로 복사하고, `SWITCH`는 `HEAD` 포인터만 변경합니다. 이후 각 브랜치에서 커밋하면 공통 부모로부터 DAG가 분기됩니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant BranchCmd as BranchCommand
    participant SwitchCmd as SwitchCommand
    participant CommitCmd as CommitCommand
    participant Repo as Repository
    participant Graph as CommitGraph

    Note over Repo: 현재 상태: HEAD="main", main -> c1

    User->>BranchCmd: BRANCH feature
    BranchCmd->>Repo: create_branch("feature")
    Note over Repo: 중복 여부 검사 후<br/>branches["feature"] = branches["main"] (c1)
    BranchCmd-->>User: Created branch: feature

    User->>SwitchCmd: SWITCH feature
    SwitchCmd->>Repo: switch_branch("feature")
    Note over Repo: 브랜치 존재 검증 후 HEAD = "feature"
    SwitchCmd-->>User: Switched to branch: feature

    User->>CommitCmd: COMMIT "Add login feature"
    CommitCmd->>Repo: commit("Add login feature")
    Repo->>Graph: add_commit(c2, parents=(c1,))
    Note over Repo: branches["feature"] = c2<br/>branches["main"]은 여전히 c1 유지
    CommitCmd-->>User: [feature c2] Add login feature
```

---

## 4. 로그 조회 (`LOG` vs `LOG --sort-by=date|author`)

`LOG`는 옵션 유무에 따라 완전히 다른 경로로 실행됩니다.

- 옵션이 없는 `LOG`: `CommitGraphAnalyzer.topological_order()`가 Kahn 알고리즘으로 부모가 항상 자식보다 먼저 나오도록 정렬하고, 브랜치 참조 정보(`[HEAD -> main]` 등)를 함께 출력합니다.
- `--sort-by=date|author`: `Repository`가 전체 커밋 목록을 가져와 직접 구현한 `MergeSorter.sort()`에 기준별 키 함수를 전달해 정렬합니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant LogCmd as LogCommand
    participant Repo as Repository
    participant Analyzer as CommitGraphAnalyzer
    participant Graph as CommitGraph
    participant Sorter as MergeSorter
    participant Formatter as OutputFormatter

    alt 옵션 없음: LOG
        User->>LogCmd: LOG
        LogCmd->>Repo: log(sort_by=None)
        Repo->>Analyzer: topological_order(graph)
        Analyzer->>Graph: get_all_commits()
        Graph-->>Analyzer: 전체 커밋 목록
        Note over Analyzer: 진입 차수(in-degree) 계산 후<br/>in-degree=0 루트 노드를 Sorter로 정렬
        Analyzer->>Sorter: sort(roots, key=(timestamp, seq, hash))
        Sorter-->>Analyzer: 정렬된 루트 목록
        loop 큐가 빌 때까지 반복
            Analyzer->>Graph: get_children(current.hash)
            Graph-->>Analyzer: 자식 커밋 해시 목록
            Note over Analyzer: 자식 in-degree 감소 후<br/>0이 된 자식들을 Sorter로 정렬해 큐에 추가
        end
        Analyzer-->>Repo: 부모 우선 위상 정렬 목록
        Repo-->>LogCmd: commits
        LogCmd->>Repo: get_branch_refs_by_commit()
        Repo-->>LogCmd: 커밋별 브랜치 라벨 맵
        LogCmd->>Formatter: format_log(commits, branch_refs, head)
        Formatter-->>User: 위상 정렬 로그 출력
    else 정렬 옵션 지정: LOG --sort-by=date|author
        User->>LogCmd: LOG --sort-by=author
        LogCmd->>Repo: log(sort_by="author")
        Repo->>Graph: get_all_commits()
        Graph-->>Repo: 전체 커밋 목록
        Repo->>Sorter: sort(commits, key=(author, timestamp, seq, hash))
        Note over Sorter: 재귀 분할 및 안정 병합(<=) 수행
        Sorter-->>Repo: 정렬된 커밋 목록
        Repo-->>LogCmd: commits
        LogCmd->>Formatter: format_log(commits)
        Formatter-->>User: 기준별 정렬 로그 출력
    end
```

---

## 5. 최단 경로 탐색(`PATH`) 및 조상 탐색(`ANCESTORS`)

- `PATH <commit1> <commit2>`: 부모-자식 간선을 무방향으로 확장하며 레벨 단위 BFS를 수행합니다. 각 노드의 인접 노드 목록을 `MergeSorter`로 `f"{hash}->"` 기준 사전순 정렬해 확장하므로 최단 경로 동률 시 사전순 최소 경로가 보장됩니다.
- `ANCESTORS <commit_hash>`: 대상 커밋의 `parents` 간선만 역방향으로 따라가며 `visited` 집합으로 중복 없이 모든 조상을 수집합니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant PathCmd as PathCommand
    participant AncCmd as AncestorsCommand
    participant Repo as Repository
    participant Analyzer as CommitGraphAnalyzer
    participant Graph as CommitGraph
    participant Sorter as MergeSorter
    participant Formatter as OutputFormatter

    User->>PathCmd: PATH c2 c3
    PathCmd->>Repo: shortest_path("c2", "c3")
    Repo->>Analyzer: shortest_path(graph, "c2", "c3")
    Analyzer->>Graph: has_commit("c2"), has_commit("c3")
    loop 레벨 단위 BFS (current_level)
        Analyzer->>Graph: get_undirected_neighbors(current)
        Graph-->>Analyzer: parents ∪ children
        Analyzer->>Sorter: sort(neighbors, key=f"{hash}->")
        Sorter-->>Analyzer: 사전순 정렬된 인접 노드
        Note over Analyzer: 미방문 노드 기록 및 predecessor 저장<br/>target 도달 시 경로 역추적 반환
    end
    Analyzer-->>Repo: ["c2", "c1", "c3"] 또는 None
    Repo-->>PathCmd: 경로 결과
    PathCmd->>Formatter: format_path(result)
    Formatter-->>User: "Path: c2 -> c1 -> c3" 또는 "No path"

    User->>AncCmd: ANCESTORS c3
    AncCmd->>Repo: ancestors("c3")
    Repo->>Analyzer: ancestors(graph, "c3")
    Analyzer->>Graph: get_commit("c3")
    loop 부모 큐(BFS)가 빌 때까지 반복
        Analyzer->>Sorter: sort(commit.parents, key=f"{hash}->")
        Sorter-->>Analyzer: 정렬된 부모 해시
        Analyzer->>Graph: get_commit(parent_hash)
        Note over Analyzer: visited로 중복 방문 방지하며 결과 누적
    end
    Analyzer-->>Repo: 조상 Commit 목록
    Repo-->>AncCmd: ancestors
    AncCmd->>Formatter: format_ancestors("c3", ancestors)
    Formatter-->>User: 조상 커밋 목록 출력
```

---

## 6. 역색인 기반 검색 (`SEARCH <keyword>` / `SEARCH --author=<name>`)

검색 명령은 `CommitGraph` 전체를 순회하지 않고 `InvertedCommitIndex`에서 후보 해시 목록만 먼저 가져옵니다. 다중 단어 질의는 후보 메시지만 토큰 단위 `AhoCorasickMatcher`로 연속 구문을 검증한 뒤, 일치한 해시에 대해서만 `CommitGraph.get_commit()`을 $O(1)$로 호출해 결과를 조합합니다.

```mermaid
sequenceDiagram
    actor User as 사용자
    participant SearchCmd as SearchCommand
    participant Repo as Repository
    participant Index as InvertedCommitIndex
    participant Graph as CommitGraph
    participant Formatter as OutputFormatter

    alt 키워드 검색: SEARCH "login"
        User->>SearchCmd: SEARCH "login"
        SearchCmd->>Repo: search_by_keyword("login")
        Repo->>Index: search_by_keyword("login")
        Note over Index: 토큰화(split + lower) -> ["login"]<br/>_keyword_index["login"] O(1) 조회
        Index-->>Repo: 일치 커밋 해시 목록 [c2]
        loop 일치한 k개 해시에 대해서만 반복
            Repo->>Graph: get_commit(hash)
            Graph-->>Repo: Commit 객체 (O(1))
        end
        Repo-->>SearchCmd: 일치 Commit 목록
    else 작성자 검색: SEARCH --author="Alice"
        User->>SearchCmd: SEARCH --author="Alice"
        SearchCmd->>Repo: search_by_author("Alice")
        Repo->>Index: search_by_author("Alice")
        Note over Index: _author_index["Alice"] O(1) 조회
        Index-->>Repo: 일치 커밋 해시 목록 [c1, c2, c3]
        loop 일치한 k개 해시에 대해서만 반복
            Repo->>Graph: get_commit(hash)
            Graph-->>Repo: Commit 객체 (O(1))
        end
        Repo-->>SearchCmd: 일치 Commit 목록
    end

    SearchCmd->>Formatter: format_search_results(commits)
    Formatter-->>User: "Found N commit(s): ..." 출력
```

---

다음 문서: [자료구조 및 알고리즘 상세 분석](./ALGORITHMS.md)
