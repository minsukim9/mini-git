"""명령 실행 결과 모델 모듈."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CommandResult:
    """명령 핸들러가 반환하는 실행 결과 객체.

    속성:
        output: 사용자에게 출력할 문자열.
        should_exit: REPL 루프를 종료할지 여부.
    """

    output: str
    should_exit: bool = False
