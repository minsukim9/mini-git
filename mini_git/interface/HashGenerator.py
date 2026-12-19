"""커밋 해시 생성기 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod
from datetime import datetime


class HashGenerator(ABC):
    """세션 내에서 중복 없는 커밋 해시를 생성하는 인터페이스."""

    @abstractmethod
    def generate(
        self,
        message: str,
        author: str,
        timestamp: datetime,
        parents: tuple[str, ...],
    ) -> str:
        """주어진 커밋 메타데이터를 바탕으로 유일한 커밋 해시를 반환한다."""

    @abstractmethod
    def reset(self) -> None:
        """저장소 재초기화 시 해시 생성기의 내부 상태를 초기화한다."""
