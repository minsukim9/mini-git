# 자료구조 및 알고리즘 상세 분석

[메인 README로 돌아가기](../README.md) | [아키텍처 및 SOLID 설계](./ARCHITECTURE.md) | [시퀀스 다이어그램](./SEQUENCE_DIAGRAMS.md) | [유저 테스트 시나리오](./USER_TEST_SCENARIOS.md)

---

이 문서는 과제 목표 5가지에 해당하는 핵심 자료구조와 알고리즘의 동작 원리, 설계 근거, 시간/공간복잡도를 정리합니다.

## 1. 커밋 그래프와 DAG(방향성 비순환 그래프)

### Git 커밋 구조가 DAG인 이유

1. **방향성 (Directed)**: 각 커밋은 0개 이상의 부모 커밋 해시(`parents: tuple[str, ...]`)를 가리키는 방향 간선을 가집니다. 최초 커밋(루트)은 부모가 0개이고, 일반 커밋은 1개, 병합 커밋은 2개 이상의 부모를 가질 수 있습니다.
2. **비순환성 (Acyclic)**:
   - 새 커밋은 **이미 그래프에 존재하는 커밋**만을 부모로 지정할 수 있습니다.
   - 커밋 객체는 `@dataclass(frozen=True)` 불변 객체이며, 커밋 해시 역시 부모 해시 목록을 포함해 SHA-256으로 계산됩니다.
   - 과거 커밋이 미래에 생성될 커밋을 가리킬 수 없으므로 순환(Cycle)이 원천적으로 불가능합니다.

```mermaid
flowchart LR
    C1["c1 (root, parents=())"] --> C2["c2 (feature, parents=(c1,))"]
    C1 --> C3["c3 (main, parents=(c1,))"]
    C2 -. "다중 부모 확장 가능" .-> M["m (parents=(c2, c3))"]
    C3 -. "다중 부모 확장 가능" .-> M
```

### `CommitGraph` 저장소 구조

- `_commits: dict[str, Commit]`: 해시맵 기반으로 임의 커밋을 평균 $O(1)$에 조회합니다.
- `_children: dict[str, list[str]]`: 부모에서 자식으로 향하는 인접 리스트를 함께 유지해 위상 정렬 및 무방향 탐색 시 전체 스캔을 방지합니다.
- `add_commit()` 호출 시 해시 중복(`DuplicateCommitError`), 자기 참조(`CycleDetectedError`), 미존재 부모(`UnknownCommitError`)를 검증합니다.

---

## 2. 부모 우선 로그 출력과 위상 정렬 (Kahn 알고리즘)

### 단순 시간순 정렬의 한계

단순히 `timestamp`로 정렬하면 시스템 시계 역전이나 동시 생성 커밋, 분기/병합 구조에서 자식이 부모보다 먼저 출력될 위험이 있습니다. 부모가 항상 자식보다 먼저 출력되도록 보장하려면 **위상 정렬(Topological Sort)** 이 필요합니다.

### `CommitGraphAnalyzer.topological_order()` 동작 단계

1. 모든 커밋 $u$의 진입 차수 `in_degree[u]`를 고유 부모 수 `len(set(u.parents))`로 초기화합니다.
2. `in_degree == 0`인 루트 커밋들을 `MergeSorter`로 `(timestamp, sequence, hash)` 기준 정렬해 큐에 넣습니다.
3. 큐에서 커밋 `current`를 꺼내 결과에 추가합니다.
4. `current`의 모든 자식 `child`에 대해 `in_degree[child]`를 1 감소시키고, 0이 된 자식들만 모아 `MergeSorter`로 정렬한 뒤 큐에 추가합니다.
5. 최종 출력된 커밋 수가 전체 커밋 수와 다르면 순환이 존재한다는 뜻이므로 `CycleDetectedError`를 발생시킵니다.

- **시간복잡도**: 그래프 순회 $O(V + E)$ + 진입 차수 0 전환 노드의 결정적 정렬 $O(V \log V)$ -> 총 $O(V \log V + E)$
- **공간복잡도**: $O(V)$

---

## 3. 최단 경로 탐색(`PATH`) 및 조상 탐색(`ANCESTORS`)

### 무방향 최단 경로와 사전순 최소 경로 보장

`PATH <commit1> <commit2>`는 커밋-부모 연결을 무방향 간선(`parents ∪ children`)으로 간주해 **간선 수가 최소인 경로**를 찾으며, 동률 시 `"hash1->hash2->..."` 문자열이 사전순으로 가장 작은 경로를 선택해야 합니다.

#### 레벨 단위 BFS + 정렬된 인접 노드 확장의 정당성

깊이 $d$에 대한 귀납법으로 사전순 최소성을 보장할 수 있습니다.

1. **기저 ($d = 0$)**: `current_level = [start_hash]`는 자명하게 `best_path` 사전순으로 정렬되어 있습니다.
2. **귀납 단계 ($d - 1 \to d$)**:
   - `current_level`의 노드들이 시작점으로부터의 사전순 최소 경로 순서대로 배치되어 있다고 가정합니다.
   - 각 노드 `u`의 무방향 인접 노드를 `MergeSorter`로 `f"{hash}->"` 기준 오름차순 정렬하여 확장합니다.
   - 어떤 미방문 노드 `v`가 `u`에 의해 처음 발견되면, `u`보다 뒤에 있는 다른 노드 `w`는 이미 `best_path(u) < best_path(w)`이므로 `w`를 거쳐 `v`로 도달하는 어떤 경로도 `u`를 거친 경로보다 사전순으로 작을 수 없습니다.
   - 따라서 같은 깊이의 모든 신규 발견 노드도 `best_path` 사전순으로 `next_level`에 추가되며, `target_hash`가 처음 발견되는 즉시 그 경로가 전역 최단 경로이자 사전순 최소 경로임이 보장됩니다.

- **시간복잡도**: $O(V + E \log(\text{deg}_{\max}))$ (인접 노드 정렬 포함)
- **공간복잡도**: $O(V)$

### 모든 조상 탐색 (`ANCESTORS`)

- 시작 커밋 자체를 제외하고 `commit.parents` 방향 간선만 따라 BFS를 수행합니다.
- `visited: set[str]` 집합으로 이미 방문한 조상을 기록하므로, 다이아몬드 형태의 다중 부모 DAG에서도 공통 조상이 중복 출력되지 않습니다.
- **시간복잡도**: $O(V + E)$ (부모 정렬 포함 시 $O(V + E \log(\text{deg}_{\max}))$)

---

## 4. 커스텀 정렬 알고리즘 (`MergeSorter`)

Python 표준 정렬 API(`sorted()`, `list.sort()`)를 일절 사용하지 않고 **분할 정복 기반 병합 정렬(Merge Sort)** 을 직접 구현했습니다.

### 동작 원리

1. **분할 (Divide)**: 리스트를 중앙 인덱스 `mid = len(items) // 2` 기준으로 왼쪽/오른쪽 절반으로 재귀 분할합니다.
2. **정복 및 병합 (Conquer & Merge)**: 크기가 1 이하가 된 부분 리스트를 `key_fn(left[i]) <= key_fn(right[j])` 비교로 병합합니다.

### 복잡도 및 특성 비교

| 항목 | `MergeSorter` (구현체) | 비고 |
| --- | --- | --- |
| 최선 시간복잡도 | $O(N \log N)$ | 분할 깊이 $\log_2 N$ × 각 레벨 병합 $N$ |
| 평균 시간복잡도 | $O(N \log N)$ | 입력 순서에 무관하게 일정한 성능 보장 |
| 최악 시간복잡도 | $O(N \log N)$ | Quick Sort의 최악 $O(N^2)$ 퇴화 없음 |
| 공간복잡도 | $O(N)$ | 병합 시 임시 리스트 할당 |
| 안정 정렬 여부 | **안정 정렬 (Stable)** | 동률 비교 시 `<=` 연산으로 왼쪽 원소를 우선 선택해 기존 상대 순서 보존 |

---

## 5. 역색인과 아호-코라식 구문 검색

### 동작 원리

커밋 생성 시점에 다음 두 개의 해시맵 인덱스를 즉시 갱신합니다.

- `_keyword_index: dict[str, dict[str, None]]`: 커밋 메시지를 공백 기준 `split()` 후 `lower()`로 정규화한 각 토큰을 키로, 해당 토큰을 포함한 커밋 해시 집합을 값으로 저장합니다.
- `_author_index: dict[str, dict[str, None]]`: 작성자 이름을 키로, 해당 작성자의 커밋 해시 집합을 값으로 저장합니다.
- `_normalized_messages: dict[str, tuple[str, ...]]`: 다중 단어 검색에서 토큰 경계를 보존한 연속 구문 검증에 사용합니다.

Python 3.7+의 `dict[str, None]`을 포스팅 컨테이너로 사용하여 $O(1)$ 중복 제거와 커밋 등록 순서 보존을 동시에 달성했습니다. 다중 단어 검색은 가장 작은 포스팅으로 후보를 축소한 뒤 `AhoCorasickMatcher`가 토큰 단위 트라이와 실패 링크를 이용해 연속 구문을 검증합니다. 따라서 `foo bar`가 `foo barista bar`에 일치하는 부분 문자열 오탐을 방지합니다.

### 전체 순회 검색 vs 역색인 검색 시간복잡도

전체 커밋 수를 $N$, 평균 메시지 길이를 $M$, 검색어에 일치하는 커밋 수를 $k$, 다중 키워드 질의의 토큰 수를 $t$, 가장 작은 포스팅 크기를 $k_{min}$, 후보 메시지 토큰 총합을 $C$라 할 때:

| 연산 | 전체 순회 검색 | 역색인 (`InvertedCommitIndex`) |
| --- | --- | --- |
| 커밋 1건 색인 비용 | $O(1)$ | $O(M)$ (메시지 토큰 수에 비례) |
| 단일 키워드 검색 (`SEARCH login`) | $O(N \cdot M)$ | $O(1 + k)$ |
| 다중 키워드 검색 (`SEARCH "add login"`) | $O(N \cdot M)$ | $O(t + k_{min} \cdot t + C)$ (후보 교집합 + 아호-코라식 검증) |
| 작성자 검색 (`SEARCH --author=Alice`) | $O(N)$ | $O(1 + k)$ |

커밋 수 $N$이 커질수록 전체 순회 검색은 선형 이상으로 느려지지만, 역색인은 일치하는 후보 수 $k$에만 비례하는 시간에 결과를 반환합니다.

---

다음 문서: [유저 테스트 시나리오 가이드](./USER_TEST_SCENARIOS.md)
