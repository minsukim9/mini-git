"""Sha256HashGenerator 단위 테스트 모듈."""

from datetime import datetime
import unittest

from mini_git.core.Sha256HashGenerator import Sha256HashGenerator


class Sha256HashGeneratorTest(unittest.TestCase):
    """커밋 해시 생성기의 세션 내 유일성 보장을 검증한다."""

    def test_hashes_are_unique_even_for_identical_metadata(self) -> None:
        """동일한 메타데이터로 반복 생성해도 세션 내 해시가 중복되지 않는다."""
        generator = Sha256HashGenerator(length=7)
        now = datetime(2024, 1, 15, 9, 0, 0)
        generated = {
            generator.generate("Same message", "Alice", now, ())
            for _ in range(100)
        }
        self.assertEqual(len(generated), 100)
