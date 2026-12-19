"""브랜치, HEAD, 작성자, 커밋 그래프 및 역색인을 조율하는 저장소 모듈."""

from collections.abc import Callable
from datetime import datetime
from typing import Any

from mini_git.exception.BranchAlreadyExistsError import BranchAlreadyExistsError
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.exception.RepositoryNotInitializedError import (
    RepositoryNotInitializedError,
)
from mini_git.exception.UnknownBranchError import UnknownBranchError
from mini_git.interface.CommitIndex import CommitIndex
from mini_git.interface.GraphAnalyzer import GraphAnalyzer
from mini_git.interface.GraphStorage import GraphStorage
from mini_git.interface.HashGenerator import HashGenerator
from mini_git.interface.Sorter import Sorter
from mini_git.model.Commit import Commit


class Repository:
    """Mini Git 저장소 상태를 관리하고 추상화된 알고리즘 서비스에 작업을 위임한다."""

    DEFAULT_BRANCH = "main"

    def __init__(
        self,
        graph: GraphStorage,
        analyzer: GraphAnalyzer,
        index: CommitIndex,
        hash_generator: HashGenerator,
        sorter: Sorter[Any],
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        """DIP 원칙에 따라 그래프, 탐색기, 역색인, 해시 생성기, 정렬기를 주입받는다."""
        self._graph = graph
        self._analyzer = analyzer
        self._index = index
        self._hash_generator = hash_generator
        self._sorter = sorter
        self._clock = clock

        self._initialized = False
        self._branches: dict[str, str | None] = {}
        self._head_branch: str | None = None
        self._current_author: str | None = None
        self._sequence = 0

    @property
    def is_initialized(self) -> bool:
        """저장소가 INIT 명령으로 초기화되었는지 반환한다."""
        return self._initialized

    @property
    def current_branch(self) -> str:
        """현재 HEAD가 가리키는 활성 브랜치 이름을 반환한다."""
        self._require_initialized()
        assert self._head_branch is not None
        return self._head_branch

    @property
    def current_author(self) -> str:
        """저장소에 설정된 현재 사용자(작성자) 이름을 반환한다."""
        self._require_initialized()
        assert self._current_author is not None
        return self._current_author

    @property
    def head_commit_hash(self) -> str | None:
        """현재 브랜치가 가리키는 최신 커밋 해시(없으면 None)를 반환한다."""
        self._require_initialized()
        assert self._head_branch is not None
        return self._branches[self._head_branch]

    def init(self, user_name: str) -> None:
        """저장소를 새로 초기화하고 main 브랜치, HEAD, 현재 작성자를 설정한다."""
        self._graph.clear()
        self._index.clear()
        self._hash_generator.reset()

        self._branches = {self.DEFAULT_BRANCH: None}
        self._head_branch = self.DEFAULT_BRANCH
        self._current_author = user_name
        self._sequence = 0
        self._initialized = True

    def create_branch(self, branch_name: str) -> None:
        """현재 HEAD 커밋을 가리키는 새 브랜치를 생성한다."""
        self._require_initialized()
        if branch_name in self._branches:
            raise BranchAlreadyExistsError(branch_name)
        self._branches[branch_name] = self.head_commit_hash

    def switch_branch(self, branch_name: str) -> None:
        """HEAD를 지정한 기존 브랜치로 이동한다."""
        self._require_initialized()
        if branch_name not in self._branches:
            raise UnknownBranchError(branch_name)
        self._head_branch = branch_name

    def commit(self, message: str, author: str | None = None) -> Commit:
        """현재 HEAD를 부모로 하는 새 커밋을 생성하고 그래프와 역색인을 갱신한다."""
        self._require_initialized()
        assert self._head_branch is not None
        assert self._current_author is not None

        commit_author = author if author is not None else self._current_author
        timestamp = self._clock()
        current_head = self._branches[self._head_branch]
        parents = (current_head,) if current_head is not None else ()

        commit_hash = self._hash_generator.generate(
            message=message,
            author=commit_author,
            timestamp=timestamp,
            parents=parents,
        )
        self._sequence += 1
        new_commit = Commit(
            hash=commit_hash,
            message=message,
            author=commit_author,
            timestamp=timestamp,
            parents=parents,
            sequence=self._sequence,
        )

        self._graph.add_commit(new_commit)
        self._index.index_commit(new_commit)
        self._branches[self._head_branch] = commit_hash
        return new_commit

    def get_branch_refs_by_commit(self) -> dict[str, list[str]]:
        """각 커밋 해시를 가리키는 브랜치 이름 목록을 정렬해 딕셔너리로 반환한다."""
        self._require_initialized()
        refs: dict[str, list[str]] = {}
        sorted_branch_names = self._sorter.sort(list(self._branches.keys()))
        for branch_name in sorted_branch_names:
            target_hash = self._branches[branch_name]
            if target_hash is not None:
                refs.setdefault(target_hash, []).append(branch_name)
        return refs

    def log(self, sort_by: str | None = None) -> list[Commit]:
        """기본 위상 정렬 또는 날짜/작성자 기준 커스텀 정렬 커밋 목록을 반환한다."""
        self._require_initialized()
        if sort_by is None:
            return self._analyzer.topological_order(self._graph)

        normalized = sort_by.lower()
        all_commits = self._graph.get_all_commits()
        if normalized == "date":
            return self._sorter.sort(all_commits, key=self._date_sort_key)
        if normalized == "author":
            return self._sorter.sort(all_commits, key=self._author_sort_key)

        raise InvalidArgsError(f"Unsupported sort criterion: {sort_by}")

    def shortest_path(self, start_hash: str, target_hash: str) -> list[str] | None:
        """두 커밋 사이의 무방향 최단 경로를 탐색기에 위임해 반환한다."""
        self._require_initialized()
        return self._analyzer.shortest_path(self._graph, start_hash, target_hash)

    def ancestors(self, commit_hash: str) -> list[Commit]:
        """특정 커밋의 모든 도달 가능한 조상 커밋 목록을 반환한다."""
        self._require_initialized()
        return self._analyzer.ancestors(self._graph, commit_hash)

    def search_by_keyword(self, keyword: str) -> list[Commit]:
        """키워드 역색인으로 후보 커밋 해시를 조회한 뒤 커밋 객체로 변환한다."""
        self._require_initialized()
        hashes = self._index.search_by_keyword(keyword)
        return self._resolve_commits(hashes)

    def search_by_author(self, author: str) -> list[Commit]:
        """작성자 역색인으로 후보 커밋 해시를 조회한 뒤 커밋 객체로 변환한다."""
        self._require_initialized()
        hashes = self._index.search_by_author(author)
        return self._resolve_commits(hashes)

    def _resolve_commits(self, commit_hashes: list[str]) -> list[Commit]:
        """해시 목록을 그래프의 O(1) 조회로 Commit 객체 리스트로 복원한다."""
        commits: list[Commit] = []
        for commit_hash in commit_hashes:
            commit = self._graph.get_commit(commit_hash)
            if commit is not None:
                commits.append(commit)
        return commits

    def _require_initialized(self) -> None:
        """저장소 초기화 여부를 검사하고 미초기화 시 예외를 발생시킨다."""
        if not self._initialized:
            raise RepositoryNotInitializedError()

    @staticmethod
    def _date_sort_key(commit: Commit) -> tuple[datetime, int, str]:
        """LOG --sort-by=date 정렬 키 (시각, 생성순번, 해시)."""
        return (commit.timestamp, commit.sequence, commit.hash)

    @staticmethod
    def _author_sort_key(commit: Commit) -> tuple[str, datetime, int, str]:
        """LOG --sort-by=author 정렬 키 (작성자, 시각, 생성순번, 해시)."""
        return (commit.author, commit.timestamp, commit.sequence, commit.hash)
