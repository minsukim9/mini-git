"""토큰 단위 아호-코라식 매처 단위 테스트 모듈."""

import unittest

from mini_git.core.AhoCorasickMatcher import AhoCorasickMatcher


class AhoCorasickMatcherTest(unittest.TestCase):
    """다중 토큰 패턴 탐색과 토큰 경계 보존을 검증한다."""

    def test_finds_any_registered_phrase_with_failure_links(self) -> None:
        """실패 링크를 거쳐 겹치는 다중 패턴을 정확히 탐색한다."""
        matcher = AhoCorasickMatcher(
            [
                ("add", "login"),
                ("login", "feature"),
                ("payment",),
            ]
        )

        self.assertTrue(matcher.contains_match(("fix", "login", "feature")))
        self.assertTrue(matcher.contains_match(("add", "payment")))
        self.assertFalse(matcher.contains_match(("add", "profile")))

    def test_matches_complete_tokens_only(self) -> None:
        """문자열 접두사가 같아도 서로 다른 토큰은 일치시키지 않는다."""
        matcher = AhoCorasickMatcher([("foo", "bar")])

        self.assertFalse(matcher.contains_match(("foo", "barista", "bar")))
        self.assertTrue(matcher.contains_match(("foo", "bar")))
