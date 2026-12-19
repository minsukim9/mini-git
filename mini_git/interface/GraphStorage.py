"""커밋 DAG 저장소 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod

from mini_git.model.Commit import Commit


class GraphStorage(ABC):
    """커밋을 방향성 비순환 그래프(DAG) 형태로 저장하고 조회하는 인터페이스."""

    @abstractmethod
    def add_commit(self, commit: Commit) -> None:
        """부모 존재 여부와 유일성을 검증한 뒤 커밋을 그래프에 추가한다."""

    @abstractmethod
    def get_commit(self, commit_hash: str) -> Commit | None:
        """해시값으로 커밋을 평균 O(1) 시간에 조회한다."""

    @abstractmethod
    def has_commit(self, commit_hash: str) -> bool:
        """주어진 커밋 해시가 그래프에 존재하는지 확인한다."""

    @abstractmethod
    def get_all_commits(self) -> list[Commit]:
        """그래프에 저장된 모든 커밋 목록을 반환한다."""

    @abstractmethod
    def get_children(self, commit_hash: str) -> tuple[str, ...]:
        """특정 커밋을 부모로 두는 자식 커밋 해시 목록을 반환한다."""

    @abstractmethod
    def get_undirected_neighbors(self, commit_hash: str) -> tuple[str, ...]:
        """특정 커밋과 인접한 모든 커밋(부모 및 자식) 해시 목록을 반환한다."""

    @abstractmethod
    def clear(self) -> None:
        """그래프의 모든 커밋과 간선 정보를 삭제한다."""
