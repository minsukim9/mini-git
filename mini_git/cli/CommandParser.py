"""따옴표와 옵션을 지원하는 CLI 입력 파서 모듈."""

import shlex

from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.model.CommandRequest import CommandRequest


class CommandParser:
    """사용자가 입력한 한 줄 문자열을 CommandRequest 객체로 변환하는 파서."""

    def parse(self, raw_line: str) -> CommandRequest | None:
        """원본 입력을 토큰화하여 명령어, 위치 인자, '--키=값' 옵션을 추출한다.

        공백만 있는 입력이면 None을 반환한다.
        따옴표가 닫히지 않았거나 옵션 형식이 잘못되면 InvalidArgsError를 발생시킨다.
        """
        stripped = raw_line.strip()
        if not stripped:
            return None

        try:
            tokens = shlex.split(stripped)
        except ValueError as exc:
            raise InvalidArgsError("Malformed quotes in input") from exc

        if not tokens:
            return None

        command_name = tokens[0].upper()
        args: list[str] = []
        options: dict[str, str] = {}

        for token in tokens[1:]:
            if token.startswith("--"):
                if "=" not in token:
                    raise InvalidArgsError(f"Expected --option=value syntax: {token}")
                opt_key, opt_val = token[2:].split("=", 1)
                normalized_key = opt_key.lower()
                if not normalized_key or normalized_key in options:
                    raise InvalidArgsError(f"Invalid option: {token}")
                options[normalized_key] = opt_val
            else:
                args.append(token)

        return CommandRequest(
            name=command_name,
            args=tuple(args),
            options=options,
        )
