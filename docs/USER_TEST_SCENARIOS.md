# 유저 테스트 시나리오 가이드

[메인 README로 돌아가기](../README.md) | [아키텍처 및 SOLID 설계](./ARCHITECTURE.md) | [시퀀스 다이어그램](./SEQUENCE_DIAGRAMS.md) | [자료구조 및 알고리즘](./ALGORITHMS.md)

---

이 문서는 실제 사용자가 `python3 main.py`를 실행해 Mini Git의 모든 기능과 예외 처리를 직접 검증할 수 있도록 구성된 단계별 수동 테스트(QA) 시나리오입니다.

## 사전 준비

터미널에서 프로젝트 루트 디렉터리로 이동한 뒤 프로그램을 실행합니다.

```bash
python3 main.py
```

프롬프트 `mini-git> `가 표시되면 아래 시나리오를 순서대로 수행합니다.
참고: 커밋 해시(7자리 16진수)와 타임스탬프는 실행 시점에 따라 달라지므로, 아래 표기에서 `<H1>`, `<H2>`, `<H3>`는 실제 화면에 출력된 해시로 치환해 입력합니다.

---

## 시나리오 1: 저장소 초기화, 브랜치 분기 및 기본 커밋 흐름

**목표**: `INIT`, `COMMIT`, `BRANCH`, `SWITCH` 명령의 대소문자 무관 동작, 공백 포함 인자 처리, 브랜치 분기 동작을 확인합니다.

### 입력 절차

```text
init "Alice Kim"
commit "Initial commit"
branch feature
switch feature
commit "Add login feature"
switch main
commit "Add payment feature"
```

### 기대 결과 예시

```text
Initialized repository.
Current branch: main
Current user: Alice Kim
[main <H1>] Initial commit
Created branch: feature
Switched to branch: feature
[feature <H2>] Add login feature
Switched to branch: main
[main <H3>] Add payment feature
```

### 확인 항목

- [ ] `init`, `commit`, `branch`, `switch`를 소문자로 입력해도 정상 실행되는가
- [ ] 공백이 포함된 사용자명(`"Alice Kim"`)과 커밋 메시지(`"Add login feature"`)가 온전히 유지되는가
- [ ] 생성된 커밋 해시 `<H1>`, `<H2>`, `<H3>`가 모두 서로 다른 7자리 문자열인가
- [ ] `switch main` 이후 커밋 시 출력 브랜치명이 `[main <H3>]`으로 바뀌는가

---

## 시나리오 2: 위상 정렬 로그(`LOG`) 및 커스텀 정렬(`LOG --sort-by`)

**전제 조건**: 시나리오 1 완료 직후 상태에서 이어서 실행합니다.

**목표**: `LOG`가 부모 커밋을 자식보다 먼저 출력하는지, `--sort-by=date` 및 `--sort-by=author` 옵션이 정상 동작하는지 확인합니다.

### 입력 절차

```text
LOG
LOG --sort-by=date
LOG --sort-by=author
```

### 기대 결과 예시

```text
commit <H1> (Alice Kim, YYYY-MM-DD HH:MM:SS)
Initial commit
commit <H2> (Alice Kim, YYYY-MM-DD HH:MM:SS) [feature]
Add login feature
commit <H3> (Alice Kim, YYYY-MM-DD HH:MM:SS) [HEAD -> main]
Add payment feature
```

### 확인 항목

- [ ] 기본 `LOG`에서 부모 커밋 `<H1>`이 자식 커밋 `<H2>`, `<H3>`보다 항상 먼저 출력되는가
- [ ] 모든 로그 항목에 커밋 해시, 작성자, 타임스탬프, 메시지가 식별 가능하게 표시되는가
- [ ] 기본 `LOG`에서 `[feature]` 및 `[HEAD -> main]` 브랜치 위치가 정확히 표시되는가
- [ ] `LOG --sort-by=date` 및 `LOG --sort-by=author`가 오류 없이 정렬된 목록을 출력하는가

---

## 시나리오 3: 무방향 최단 경로(`PATH`) 및 조상 탐색(`ANCESTORS`)

**전제 조건**: 시나리오 1 완료 직후 상태에서 이어서 실행합니다 (`<H1>`이 `<H2>`와 `<H3>`의 공통 부모).

**목표**: 브랜치를 가로지르는 무방향 최단 경로, 동일 커밋 경로, 조상 목록 출력, 루트 커밋의 조상 없음 처리를 확인합니다.

### 입력 절차

```text
PATH <H2> <H3>
PATH <H1> <H1>
ANCESTORS <H3>
ANCESTORS <H1>
```

### 기대 결과 예시

```text
Path: <H2> -> <H1> -> <H3>
Path: <H1>
Ancestors of <H3> (1):
- <H1> (Alice Kim, YYYY-MM-DD HH:MM:SS): Initial commit
No ancestors for <H1>.
```

### 확인 항목

- [ ] `PATH <H2> <H3>`가 공통 부모 `<H1>`을 경유하는 2간선 최단 경로(`<H2> -> <H1> -> <H3>`)를 출력하는가
- [ ] `PATH <H1> <H1>`이 `Path: <H1>`을 출력하는가
- [ ] `ANCESTORS <H3>`에 부모 `<H1>`만 포함되고 형제 커밋 `<H2>`는 포함되지 않는가
- [ ] 루트 커밋에 대해 `ANCESTORS <H1>`이 조상 없음 메시지를 출력하는가

---

## 시나리오 4: 역색인 검색 (`SEARCH <keyword>`, `SEARCH --author=<name>`)

**전제 조건**: 시나리오 1 완료 직후 상태에서 이어서 실행합니다.

**목표**: 대소문자 정규화 키워드 검색, 다중 단어 구문 검색, 작성자 검색, 미일치 검색 결과를 확인합니다.

### 입력 절차

```text
SEARCH "LOGIN"
search "Add payment"
SEARCH "nonexistent"
SEARCH --author="Alice Kim"
SEARCH --author="Bob"
```

### 기대 결과 예시

```text
Found 1 commit:

- <H2>: Add login feature (Alice Kim, YYYY-MM-DD HH:MM:SS)

Found 1 commit:

- <H3>: Add payment feature (Alice Kim, YYYY-MM-DD HH:MM:SS)

Found 0 commits.

Found 3 commits:

- <H1>: Initial commit (Alice Kim, YYYY-MM-DD HH:MM:SS)
- <H2>: Add login feature (Alice Kim, YYYY-MM-DD HH:MM:SS)
- <H3>: Add payment feature (Alice Kim, YYYY-MM-DD HH:MM:SS)

Found 0 commits.
```

### 확인 항목

- [ ] 대문자 `"LOGIN"`으로 검색해도 소문자 토큰 `"login"`이 포함된 `<H2>`를 찾는가
- [ ] 공백 포함 구문 `"Add payment"`이 `<H3>`만 정확히 반환하는가
- [ ] `SEARCH --author="Alice Kim"`이 해당 작성자의 커밋 3건을 모두 반환하는가
- [ ] 존재하지 않는 키워드/작성자 검색 시 `Found 0 commits.`를 출력하는가

---

## 시나리오 5: 연결되지 않은 커밋 간 `No path` 검증

**목표**: 최초 커밋 이전에 브랜치를 분기하여 서로 다른 두 루트 커밋을 만들었을 때 `PATH`가 `No path`를 출력하는지 확인합니다.

### 입력 절차

```text
INIT "Bob"
BRANCH standalone
COMMIT "Main root commit"
SWITCH standalone
COMMIT "Standalone root commit"
PATH <MAIN_ROOT_HASH> <STANDALONE_ROOT_HASH>
```

### 기대 결과 예시

```text
Initialized repository.
Current branch: main
Current user: Bob
Created branch: standalone
[main <MAIN_ROOT_HASH>] Main root commit
Switched to branch: standalone
[standalone <STANDALONE_ROOT_HASH>] Standalone root commit
No path
```

### 확인 항목

- [ ] `INIT "Bob"` 재실행 시 이전 저장소 커밋/브랜치가 깨끗하게 초기화되는가
- [ ] 서로 다른 연결 요소에 속한 두 루트 커밋에 대해 정확히 `No path`가 출력되는가

---

## 시나리오 6: 예외 처리, 경계 조건 및 종료 검증

**목표**: 잘못된 인자, 존재하지 않는 브랜치/커밋, 미초기화 실행, 따옴표 오류, 종료 명령이 REPL을 중단시키지 않고 표준 에러 메시지를 출력하는지 확인합니다.

### 새 세션에서 실행할 입력 절차

```text
COMMIT "Before init"
INIT "Tester"
COMMIT "Unclosed quote
COMMIT ""
BRANCH main
SWITCH ghost
PATH 0000000 1111111
ANCESTORS 0000000
LOG --sort-by=invalid
LOG --sort-by
SEARCH --author=
UNKNOWN_CMD
quit
```

### 기대 결과 검증표

| 번호 | 입력 명령어 | 기대 출력(접두사 또는 정확 일치) | 통과 여부 |
| --- | --- | --- | --- |
| 1 | `COMMIT "Before init"` | `Repository not initialized. Run INIT <user_name> first.` | [ ] |
| 2 | `INIT "Tester"` | `Initialized repository.` (정상 초기화) | [ ] |
| 3 | `COMMIT "Unclosed quote` | `Invalid args: Malformed quotes in input` | [ ] |
| 4 | `COMMIT ""` | `Invalid args: Usage: COMMIT "<message>"` | [ ] |
| 5 | `BRANCH main` | `Branch already exists: main` | [ ] |
| 6 | `SWITCH ghost` | `Unknown branch: ghost` | [ ] |
| 7 | `PATH 0000000 1111111` | `Unknown commit: 0000000` | [ ] |
| 8 | `ANCESTORS 0000000` | `Unknown commit: 0000000` | [ ] |
| 9 | `LOG --sort-by=invalid` | `Invalid args: Usage: LOG [--sort-by=date\|author]` | [ ] |
| 10 | `LOG --sort-by` | `Invalid args: Expected --option=value syntax: --sort-by` | [ ] |
| 11 | `SEARCH --author=` | `Invalid args: Usage: SEARCH --author=<name>` | [ ] |
| 12 | `UNKNOWN_CMD` | `Invalid args: Unknown command: UNKNOWN_CMD` | [ ] |
| 13 | `quit` (또는 `exit`) | `Bye.` 출력 후 프로세스 정상 종료 (종료 코드 0) | [ ] |

---

## 자동화 테스트 병행 실행

수동 시나리오 외에 다이아몬드 DAG 다중 부모 위상 정렬, 최단 경로 사전순 동률 처리, 다중 작성자 정렬 안정성, AST 제약조건 검증은 아래 명령으로 일괄 검증할 수 있습니다.

```bash
python3 -m unittest discover -s tests -p "*Test.py" -v
```
