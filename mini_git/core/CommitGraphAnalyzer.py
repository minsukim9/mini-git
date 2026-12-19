"""커밋 DAG 위상 정렬, 최단 경로, 조상 탐색 알고리즘 구현 모듈."""

from collections import deque
from typing import Any

from mini_git.exception.CycleDetectedError import CycleDetectedError
from mini_git.exception.UnknownCommitError import UnknownCommitError
from mini_git.interface.GraphAnalyzer import GraphAnalyzer
from mini_git.interface.GraphStorage import GraphStorage
from mini_git.interface.Sorter import Sorter
from mini_git.model.Commit import Commit


class CommitGraphAnalyzer(GraphAnalyzer):
    """커밋 DAG에서 위상 정렬, 무방향 최단 경로, 전체 조상 탐색을 수행한다."""

    def __init__(self, sorter: Sorter[Any]) -> None:
        """결정적 정렬 순서를 보장하기 위해 Sorter 추상체를 주입받는다."""
        self._sorter = sorter

    def topological_order(self, graph: GraphStorage) -> list[Commit]:
        """Kahn 알고리즘으로 부모 커밋이 항상 자식보다 먼저 나오도록 정렬한다.

        진입 차수가 0인 커밋이 여러 개일 때는 (시각, 생성순번, 해시) 순으로 결정적 처리한다.
        """
        all_commits = graph.get_all_commits()
        if not all_commits:
            return []

        in_degree: dict[str, int] = {}
        for commit in all_commits:
            # 중복 부모 표기가 있더라도 고유 부모 개수만 진입 차수로 계산한다.
            in_degree[commit.hash] = len(set(commit.parents))

        roots = [commit for commit in all_commits if in_degree[commit.hash] == 0]
        sorted_roots = self._sorter.sort(roots, key=self._commit_order_key)

        queue: deque[Commit] = deque(sorted_roots)
        ordered: list[Commit] = []

        while queue:
            current = queue.popleft()
            ordered.append(current)

            newly_ready: list[Commit] = []
            for child_hash in graph.get_children(current.hash):
                in_degree[child_hash] -= 1
                if in_degree[child_hash] == 0:
                    child_commit = graph.get_commit(child_hash)
                    if child_commit is not None:
                        newly_ready.append(child_commit)

            if newly_ready:
                sorted_children = self._sorter.sort(
                    newly_ready,
                    key=self._commit_order_key,
                )
                queue.extend(sorted_children)

        if len(ordered) != len(all_commits):
            raise CycleDetectedError("커밋 그래프에 순환이 존재하여 위상 정렬할 수 없습니다.")

        return ordered

    def shortest_path(
        self,
        graph: GraphStorage,
        start_hash: str,
        target_hash: str,
    ) -> list[str] | None:
        """무방향 간선 기준 BFS로 두 커밋 사이의 최단 경로를 탐색한다.

        최단 경로가 여러 개면 'hash1->hash2->...' 문자열 기준 사전순이 가장 작은 경로를 선택한다.
        """
        if not graph.has_commit(start_hash):
            raise UnknownCommitError(start_hash)
        if not graph.has_commit(target_hash):
            raise UnknownCommitError(target_hash)

        if start_hash == target_hash:
            return [start_hash]

        visited: set[str] = {start_hash}
        predecessor: dict[str, str] = {}
        current_level: list[str] = [start_hash]

        # 레벨 단위 BFS와 정렬된 인접 노드 확장을 통해 매 깊이에서 사전순 최소 경로 불변식을 유지한다.
        while current_level:
            next_level: list[str] = []
            for current_hash in current_level:
                neighbors = graph.get_undirected_neighbors(current_hash)
                sorted_neighbors = self._sorter.sort(
                    neighbors,
                    key=self._path_segment_key,
                )

                for neighbor_hash in sorted_neighbors:
                    if neighbor_hash in visited:
                        continue
                    visited.add(neighbor_hash)
                    predecessor[neighbor_hash] = current_hash
                    if neighbor_hash == target_hash:
                        return self._reconstruct_path(predecessor, start_hash, target_hash)
                    next_level.append(neighbor_hash)

            current_level = next_level

        return None

    def ancestors(self, graph: GraphStorage, commit_hash: str) -> list[Commit]:
        """부모 간선을 따라 BFS를 수행해 도달 가능한 모든 조상 커밋을 중복 없이 수집한다."""
        start_commit = graph.get_commit(commit_hash)
        if start_commit is None:
            raise UnknownCommitError(commit_hash)

        visited: set[str] = set()
        queue: deque[str] = deque()
        result: list[Commit] = []

        initial_parents = self._sorter.sort(
            list(dict.fromkeys(start_commit.parents)),
            key=self._path_segment_key,
        )
        for parent_hash in initial_parents:
            if parent_hash not in visited:
                visited.add(parent_hash)
                queue.append(parent_hash)

        while queue:
            current_hash = queue.popleft()
            current_commit = graph.get_commit(current_hash)
            if current_commit is None:
                continue
            result.append(current_commit)

            sorted_parents = self._sorter.sort(
                list(dict.fromkeys(current_commit.parents)),
                key=self._path_segment_key,
            )
            for parent_hash in sorted_parents:
                if parent_hash not in visited:
                    visited.add(parent_hash)
                    queue.append(parent_hash)

        return result

    @staticmethod
    def _reconstruct_path(
        predecessor: dict[str, str],
        start_hash: str,
        target_hash: str,
    ) -> list[str]:
        """선행 노드 맵을 역추적하여 시작점에서 목표점까지의 경로 리스트를 복원한다."""
        reversed_path: list[str] = [target_hash]
        cursor = target_hash
        while cursor != start_hash:
            cursor = predecessor[cursor]
            reversed_path.append(cursor)
        reversed_path.reverse()
        return reversed_path

    @staticmethod
    def _commit_order_key(commit: Commit) -> tuple[Any, int, str]:
        """위상 정렬 동률 처리를 위한 결정적 정렬 키."""
        return (commit.timestamp, commit.sequence, commit.hash)

    @staticmethod
    def _path_segment_key(commit_hash: str) -> str:
        """'hash1->hash2->...' 문자열 사전순 비교와 일치하는 세그먼트 정렬 키."""
        return f"{commit_hash}->"
