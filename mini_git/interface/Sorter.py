"""정렬 알고리즘 추상 인터페이스 모듈."""

from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class Sorter(ABC, Generic[T]):
    """Python 내장 정렬 API 없이 시퀀스를 정렬하는 추상 인터페이스."""

    @abstractmethod
    def sort(
        self,
        items: Sequence[T],
        key: Callable[[T], Any] | None = None,
    ) -> list[T]:
        """원본을 변경하지 않고 key 기준으로 정렬된 새 리스트를 반환한다."""
