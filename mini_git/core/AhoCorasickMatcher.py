"""토큰 시퀀스에서 다중 구문을 찾는 아호-코라식 매처 모듈."""

from collections import deque
from collections.abc import Sequence


class AhoCorasickMatcher:
    """토큰 단위 트라이와 실패 링크로 하나 이상의 구문을 동시에 탐색한다."""

    def __init__(self, patterns: Sequence[Sequence[str]]) -> None:
        """비어 있지 않은 패턴들로 아호-코라식 오토마톤을 구성한다."""
        self._transitions: list[dict[str, int]] = [{}]
        self._failures: list[int] = [0]
        self._outputs: list[bool] = [False]

        pattern_count = 0
        for pattern in patterns:
            if not pattern:
                continue
            self._insert(pattern)
            pattern_count += 1

        if pattern_count == 0:
            raise ValueError("하나 이상의 비어 있지 않은 패턴이 필요합니다.")

        self._build_failure_links()

    def contains_match(self, tokens: Sequence[str]) -> bool:
        """입력 토큰열에 등록된 패턴이 하나라도 연속으로 등장하는지 반환한다."""
        state = 0
        for token in tokens:
            while state != 0 and token not in self._transitions[state]:
                state = self._failures[state]

            state = self._transitions[state].get(token, 0)
            if self._outputs[state]:
                return True

        return False

    def _insert(self, pattern: Sequence[str]) -> None:
        """패턴 토큰을 트라이에 삽입하고 종결 상태를 표시한다."""
        state = 0
        for token in pattern:
            next_state = self._transitions[state].get(token)
            if next_state is None:
                next_state = len(self._transitions)
                self._transitions[state][token] = next_state
                self._transitions.append({})
                self._failures.append(0)
                self._outputs.append(False)
            state = next_state
        self._outputs[state] = True

    def _build_failure_links(self) -> None:
        """BFS로 각 상태의 실패 링크와 상속된 출력 상태를 계산한다."""
        queue: deque[int] = deque()
        for child_state in self._transitions[0].values():
            queue.append(child_state)

        while queue:
            state = queue.popleft()
            for token, child_state in self._transitions[state].items():
                queue.append(child_state)
                fallback = self._failures[state]

                while fallback != 0 and token not in self._transitions[fallback]:
                    fallback = self._failures[fallback]

                self._failures[child_state] = self._transitions[fallback].get(token, 0)
                failure_state = self._failures[child_state]
                self._outputs[child_state] = (
                    self._outputs[child_state] or self._outputs[failure_state]
                )
