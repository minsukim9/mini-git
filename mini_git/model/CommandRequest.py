"""파싱된 CLI 명령 요청 모델 모듈."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CommandRequest:
    """사용자 입력 한 줄을 파싱한 불변 명령 요청 객체.

    속성:
        name: 대문자로 정규화된 명령어 이름.
        args: 위치 인자 튜플.
        options: '--키=값' 형식으로 파싱된 옵션 딕셔너리.
    """

    name: str
    args: tuple[str, ...]
    options: dict[str, str]
