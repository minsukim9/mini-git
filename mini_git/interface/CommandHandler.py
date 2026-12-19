"""CLI 명령어 핸들러 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod

from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class CommandHandler(ABC):
    """단일 CLI 명령의 검증과 실행을 담당하는 추상 인터페이스."""

    @property
    @abstractmethod
    def name(self) -> str:
        """대문자로 정규화된 명령어 이름을 반환한다 (예: 'INIT', 'COMMIT')."""

    @abstractmethod
    def execute(self, request: CommandRequest) -> CommandResult:
        """명령 인자를 검증하고 비즈니스 로직을 실행한 뒤 결과를 반환한다."""
