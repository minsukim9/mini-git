"""SHA-256 기반 세션 유일 해시 생성기 구현 모듈."""

from datetime import datetime
import hashlib

from mini_git.interface.HashGenerator import HashGenerator


class Sha256HashGenerator(HashGenerator):
    """세션 내에서 중복이 발생하지 않는 단축 SHA-256 커밋 해시 생성기."""

    def __init__(self, length: int = 7) -> None:
        """생성할 단축 해시 길이를 검증하고 내부 상태를 초기화한다."""
        if length < 4 or length > 64:
            raise ValueError("해시 길이는 4자 이상 64자 이하이어야 합니다.")
        self._length = length
        self._counter = 0
        self._used_hashes: set[str] = set()

    def generate(
        self,
        message: str,
        author: str,
        timestamp: datetime,
        parents: tuple[str, ...],
    ) -> str:
        """메타데이터와 카운터, 논스를 조합해 충돌 없는 단축 SHA-256 해시를 생성한다."""
        self._counter += 1
        nonce = 0
        parent_str = ",".join(parents)

        while True:
            payload = (
                f"{self._counter}|{nonce}|{timestamp.isoformat()}|"
                f"{author}|{message}|{parent_str}"
            )
            candidate = hashlib.sha256(payload.encode("utf-8")).hexdigest()[: self._length]
            # 이미 발급된 해시와 충돌하면 논스를 증가시켜 세션 내 유일성을 보장한다.
            if candidate not in self._used_hashes:
                self._used_hashes.add(candidate)
                return candidate
            nonce += 1

    def reset(self) -> None:
        """저장소 초기화 시 카운터와 발급 이력을 모두 비운다."""
        self._counter = 0
        self._used_hashes.clear()
