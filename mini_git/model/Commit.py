"""커밋 DAG의 정점을 표현하는 불변 도메인 모델 모듈."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Commit:
    """커밋 그래프(DAG)에 저장되는 불변 커밋 노드.

    속성:
        hash: 세션 내 유일한 커밋 식별 해시.
        message: 커밋 메시지.
        author: 커밋 작성자 이름.
        timestamp: 커밋 생성 시각.
        parents: 부모 커밋 해시 목록(0개 이상).
        sequence: 세션 내 생성 순서를 나타내는 단조 증가 번호.
    """

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...] = ()
    sequence: int = 0
