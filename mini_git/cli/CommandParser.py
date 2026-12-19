"""따옴표와 옵션을 지원하는 CLI 입력 파서 모듈."""

import shlex

from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.model.CommandRequest import CommandRequest


class CommandParser:
    """사용자가 입력한 한 줄 문자열을 CommandRequest 객체로 변환하는 파서."""

    SUPPORTED_OPTIONS = {
        "LOG": frozenset({"sort-by"}),
        "SEARCH": frozenset({"author"}),
    }

    def parse(self, raw_line: str) -> CommandRequest | None:
        """원본 입력을 토큰화하여 명령어, 위치 인자, '--키=값' 옵션을 추출한다.

        공백만 있는 입력이면 None을 반환한다.
        따옴표가 닫히지 않았거나 옵션 형식이 잘못되면 InvalidArgsError를 발생시킨다.
        """
        stripped = raw_line.strip()
        if not stripped:
            return None

        raw_tokens = self._split_raw_tokens(stripped)
        tokens: list[str] = []
        try:
            for raw_token in raw_tokens:
                parsed_token = shlex.split(raw_token)
                tokens.append(parsed_token[0])
        except ValueError as exc:
            raise InvalidArgsError("Malformed quotes in input") from exc

        if not tokens:
            return None

        command_name = tokens[0].upper()
        args: list[str] = []
        options: dict[str, str] = {}

        supported_options = self.SUPPORTED_OPTIONS.get(command_name, frozenset())
        for token, raw_token in zip(tokens[1:], raw_tokens[1:]):
            is_unquoted_option = raw_token.startswith("--")
            option_key = (
                token[2:].split("=", 1)[0].lower() if is_unquoted_option else ""
            )
            if is_unquoted_option and token.startswith("--="):
                raise InvalidArgsError(f"Invalid option: {token}")
            if option_key in supported_options:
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

    @staticmethod
    def _split_raw_tokens(raw_line: str) -> list[str]:
        """따옴표와 이스케이프 문자를 유지한 원본 토큰 단위로 입력을 분리한다."""
        tokens: list[str] = []
        current: list[str] = []
        quote: str | None = None
        escaped = False

        for character in raw_line:
            if escaped:
                current.append(character)
                escaped = False
                continue

            if character == "\\" and quote != "'":
                current.append(character)
                escaped = True
                continue

            if quote is not None:
                current.append(character)
                if character == quote:
                    quote = None
                continue

            if character in {"'", '"'}:
                current.append(character)
                quote = character
            elif character.isspace():
                if current:
                    tokens.append("".join(current))
                    current = []
            else:
                current.append(character)

        if current:
            tokens.append("".join(current))
        return tokens
