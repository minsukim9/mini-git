"""커밋 역색인 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod

from mini_git.model.Commit import Commit


class CommitIndex(ABC):
    """키워드와 작성자 기준으로 커밋을 빠르게 조회하기 위한 역색인 인터페이스."""

    @abstractmethod
    def index_commit(self, commit: Commit) -> None:
        """새 커밋의 메시지와 작성자 정보를 역색인에 등록한다."""

    @abstractmethod
    def search_by_keyword(self, query: str) -> list[str]:
        """키워드 질의에 일치하는 커밋 해시 목록을 반환한다."""

    @abstractmethod
    def search_by_author(self, author: str) -> list[str]:
        """특정 작성자가 생성한 커밋 해시 목록을 반환한다."""

    @abstractmethod
    def clear(self) -> None:
        """역색인에 저장된 모든 항목을 비운다."""
