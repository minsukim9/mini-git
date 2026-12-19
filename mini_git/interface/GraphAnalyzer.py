"""커밋 그래프 탐색 알고리즘 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod

from mini_git.interface.GraphStorage import GraphStorage
from mini_git.model.Commit import Commit


class GraphAnalyzer(ABC):
    """커밋 DAG 위에서 위상 정렬, 최단 경로, 조상 탐색을 수행하는 인터페이스."""

    @abstractmethod
    def topological_order(self, graph: GraphStorage) -> list[Commit]:
        """모든 부모 커밋이 자식 커밋보다 먼저 나오도록 위상 정렬 결과를 반환한다."""

    @abstractmethod
    def shortest_path(
        self,
        graph: GraphStorage,
        start_hash: str,
        target_hash: str,
    ) -> list[str] | None:
        """무방향 간선 기준 최단 경로 중 사전순 최소 경로를 반환하며 없으면 None을 반환한다."""

    @abstractmethod
    def ancestors(self, graph: GraphStorage, commit_hash: str) -> list[Commit]:
        """특정 커밋에서 부모 간선을 따라 도달 가능한 모든 조상 커밋을 반환한다."""
