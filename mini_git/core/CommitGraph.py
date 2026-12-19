"""메모리 기반 커밋 DAG 저장소 구현 모듈."""

from mini_git.exception.CycleDetectedError import CycleDetectedError
from mini_git.exception.DuplicateCommitError import DuplicateCommitError
from mini_git.exception.UnknownCommitError import UnknownCommitError
from mini_git.interface.GraphStorage import GraphStorage
from mini_git.model.Commit import Commit


class CommitGraph(GraphStorage):
    """커밋을 해시맵과 자식 인접 리스트로 관리하는 방향성 비순환 그래프(DAG)."""

    def __init__(self) -> None:
        """커밋 저장소와 부모->자식 인접 리스트를 초기화한다."""
        self._commits: dict[str, Commit] = {}
        self._children: dict[str, list[str]] = {}

    def add_commit(self, commit: Commit) -> None:
        """커밋 유일성과 부모 존재 여부를 검증한 뒤 DAG에 커밋을 추가한다.

        이미 존재하는 커밋만 부모로 참조할 수 있고 커밋은 불변이므로
        구조적으로 방향성 순환(Cycle)이 생성될 수 없다.
        """
        if commit.hash in self._commits:
            raise DuplicateCommitError(commit.hash)

        seen_parents: set[str] = set()
        for parent_hash in commit.parents:
            if parent_hash == commit.hash:
                raise CycleDetectedError(f"자기 자신을 부모로 참조할 수 없습니다: {commit.hash}")
            if parent_hash not in self._commits:
                raise UnknownCommitError(parent_hash)
            seen_parents.add(parent_hash)

        self._commits[commit.hash] = commit
        self._children[commit.hash] = []
        for parent_hash in seen_parents:
            self._children[parent_hash].append(commit.hash)

    def get_commit(self, commit_hash: str) -> Commit | None:
        """해시맵에서 커밋을 평균 O(1) 시간에 조회하며 없으면 None을 반환한다."""
        return self._commits.get(commit_hash)

    def has_commit(self, commit_hash: str) -> bool:
        """주어진 해시의 커밋이 저장되어 있는지 여부를 반환한다."""
        return commit_hash in self._commits

    def get_all_commits(self) -> list[Commit]:
        """저장된 모든 커밋 객체의 새 리스트를 반환한다."""
        return list(self._commits.values())

    def get_children(self, commit_hash: str) -> tuple[str, ...]:
        """지정한 커밋을 부모로 가지는 자식 커밋 해시 튜플을 반환한다."""
        if commit_hash not in self._commits:
            raise UnknownCommitError(commit_hash)
        return tuple(self._children[commit_hash])

    def get_undirected_neighbors(self, commit_hash: str) -> tuple[str, ...]:
        """부모와 자식을 모두 무방향 인접 노드로 합쳐 중복 없이 반환한다."""
        commit = self._commits.get(commit_hash)
        if commit is None:
            raise UnknownCommitError(commit_hash)

        neighbor_map: dict[str, None] = {}
        for parent_hash in commit.parents:
            neighbor_map[parent_hash] = None
        for child_hash in self._children[commit_hash]:
            neighbor_map[child_hash] = None
        return tuple(neighbor_map.keys())

    def clear(self) -> None:
        """저장된 모든 커밋과 자식 인접 정보를 초기화한다."""
        self._commits.clear()
        self._children.clear()
