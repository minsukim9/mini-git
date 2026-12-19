"""InvertedCommitIndex 단위 테스트 모듈."""

from datetime import datetime
import unittest

from mini_git.core.InvertedCommitIndex import InvertedCommitIndex
from mini_git.model.Commit import Commit


class InvertedCommitIndexTest(unittest.TestCase):
    """키워드 및 작성자 역색인 검색 정확성을 검증한다."""

    def setUp(self) -> None:
        """샘플 커밋 3건을 역색인에 등록한다."""
        self.index = InvertedCommitIndex()
        t = datetime(2024, 1, 15, 9, 0, 0)
        self.c1 = Commit("h1", "Add Login Feature", "Alice", t, (), 1)
        self.c2 = Commit("h2", "Fix login login bug", "Bob", t, ("h1",), 2)
        self.c3 = Commit("h3", "Add payment feature", "Alice", t, ("h2",), 3)
        for commit in (self.c1, self.c2, self.c3):
            self.index.index_commit(commit)

    def test_single_keyword_lookup_case_insensitive_and_deduplicated(self) -> None:
        """단일 키워드 조회는 대소문자를 무시하고 중복 커밋 없이 반환한다."""
        self.assertEqual(self.index.search_by_keyword("LOGIN"), ["h1", "h2"])
        self.assertEqual(self.index.search_by_keyword("feature"), ["h1", "h3"])
        self.assertEqual(self.index.search_by_keyword("missing"), [])

    def test_multi_word_keyword_search_uses_intersection(self) -> None:
        """다중 단어 검색은 포스팅 교집합과 정규화 구문 일치를 검증한다."""
        self.assertEqual(self.index.search_by_keyword("Add login"), ["h1"])
        self.assertEqual(self.index.search_by_keyword("login add"), [])

    def test_multi_word_search_respects_token_boundaries(self) -> None:
        """부분 문자열이 아닌 연속된 전체 토큰으로만 다중 단어 구문을 검색한다."""
        misleading = Commit(
            "h4",
            "foo barista bar",
            "Alice",
            self.c1.timestamp,
            ("h3",),
            4,
        )
        self.index.index_commit(misleading)

        self.assertEqual(self.index.search_by_keyword("foo bar"), [])

    def test_author_lookup(self) -> None:
        """작성자 역색인에서 정확한 작성자별 커밋 목록을 반환한다."""
        self.assertEqual(self.index.search_by_author("Alice"), ["h1", "h3"])
        self.assertEqual(self.index.search_by_author("Bob"), ["h2"])
        self.assertEqual(self.index.search_by_author("Charlie"), [])
