"""MergeSorter 단위 테스트 모듈."""

import unittest

from mini_git.core.MergeSorter import MergeSorter


class MergeSorterTest(unittest.TestCase):
    """직접 구현한 병합 정렬(MergeSorter)의 정확성과 안정성을 검증한다."""

    def setUp(self) -> None:
        """테스트용 MergeSorter 인스턴스를 생성한다."""
        self.sorter: MergeSorter[object] = MergeSorter()

    def test_sort_numbers_and_does_not_mutate_input(self) -> None:
        """숫자 리스트 정렬 시 원본을 변경하지 않고 오름차순 결과를 반환한다."""
        original = [5, 1, 4, 2, 8, 0, 2]
        result = self.sorter.sort(original)
        self.assertEqual(result, [0, 1, 2, 2, 4, 5, 8])
        self.assertEqual(original, [5, 1, 4, 2, 8, 0, 2])

    def test_sort_empty_and_single(self) -> None:
        """빈 리스트와 단일 원소 리스트를 안전하게 처리한다."""
        self.assertEqual(self.sorter.sort([]), [])
        self.assertEqual(self.sorter.sort([42]), [42])

    def test_stability_preserves_relative_order_for_equal_keys(self) -> None:
        """동일한 키를 가진 원소들의 상대적 순서가 유지되는지(안정 정렬) 검증한다."""
        items = [("b", 1), ("a", 2), ("b", 3), ("a", 4), ("b", 5)]
        result = self.sorter.sort(items, key=lambda pair: pair[0])
        self.assertEqual(result, [("a", 2), ("a", 4), ("b", 1), ("b", 3), ("b", 5)])
