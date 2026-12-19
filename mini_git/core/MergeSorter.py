"""Python 내장 정렬 API 없이 직접 구현한 병합 정렬 모듈."""

from collections.abc import Callable, Sequence
from typing import Any, TypeVar

from mini_git.interface.Sorter import Sorter

T = TypeVar("T")


class MergeSorter(Sorter[T]):
    """안정 정렬을 보장하는 O(N log N) 병합 정렬(Merge Sort) 구현체.

    시간복잡도:
        - 최선 / 평균 / 최악: O(N log N)
    공간복잡도:
        - 병합용 보조 배열로 O(N) 사용
    안정성:
        - 동일 키 비교 시 왼쪽 원소를 먼저 선택(<=)하여 입력 순서를 유지하는 안정 정렬
    """

    def sort(
        self,
        items: Sequence[T],
        key: Callable[[T], Any] | None = None,
    ) -> list[T]:
        """원본 시퀀스를 복사한 뒤 재귀 병합 정렬로 새 정렬 리스트를 반환한다."""
        copied = list(items)
        if len(copied) <= 1:
            return copied

        key_fn: Callable[[T], Any] = key if key is not None else self._identity
        return self._merge_sort(copied, key_fn)

    def _merge_sort(self, items: list[T], key_fn: Callable[[T], Any]) -> list[T]:
        """리스트를 절반으로 분할해 각각 정렬한 뒤 병합한다."""
        length = len(items)
        if length <= 1:
            return items

        mid = length // 2
        left_sorted = self._merge_sort(items[:mid], key_fn)
        right_sorted = self._merge_sort(items[mid:], key_fn)
        return self._merge(left_sorted, right_sorted, key_fn)

    def _merge(
        self,
        left: list[T],
        right: list[T],
        key_fn: Callable[[T], Any],
    ) -> list[T]:
        """정렬된 두 부분 리스트를 안정적으로 병합한다."""
        merged: list[T] = []
        left_idx = 0
        right_idx = 0
        left_len = len(left)
        right_len = len(right)

        while left_idx < left_len and right_idx < right_len:
            # 동률일 때 왼쪽 원소를 우선 선택해 안정 정렬(Stable Sort)을 유지한다.
            if key_fn(left[left_idx]) <= key_fn(right[right_idx]):
                merged.append(left[left_idx])
                left_idx += 1
            else:
                merged.append(right[right_idx])
                right_idx += 1

        if left_idx < left_len:
            merged.extend(left[left_idx:])
        if right_idx < right_len:
            merged.extend(right[right_idx:])

        return merged

    @staticmethod
    def _identity(value: T) -> Any:
        """비교 키가 주어지지 않았을 때 원소 자체를 반환하는 기본 키 함수."""
        return value
