"""대화형 REPL 실행기 모듈."""

from collections.abc import Callable

from mini_git.cli.CommandParser import CommandParser
from mini_git.command.CommandDispatcher import CommandDispatcher
from mini_git.exception.MiniGitError import MiniGitError
from mini_git.model.CommandResult import CommandResult


class MiniGitCLI:
    """mini-git> 프롬프트에서 입력 파싱, 실행, 출력을 반복하는 REPL 실행기."""

    def __init__(
        self,
        parser: CommandParser,
        dispatcher: CommandDispatcher,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
        prompt: str = "mini-git> ",
    ) -> None:
        """파서, 디스패처 및 테스트 가능성을 위한 입출력 함수를 주입받는다."""
        self._parser = parser
        self._dispatcher = dispatcher
        self._input_fn = input_fn
        self._output_fn = output_fn
        self._prompt = prompt

    def execute_line(self, raw_line: str) -> CommandResult | None:
        """한 줄의 명령을 파싱하고 실행하며 도메인 예외를 출력 결과로 변환한다."""
        try:
            request = self._parser.parse(raw_line)
            if request is None:
                return None
            return self._dispatcher.dispatch(request)
        except MiniGitError as exc:
            return CommandResult(output=str(exc))

    def run(self) -> None:
        """종료 명령이나 EOF/인터럽트가 발생할 때까지 REPL 루프를 실행한다."""
        while True:
            try:
                raw_line = self._input_fn(self._prompt)
            except (EOFError, KeyboardInterrupt):
                self._output_fn("")
                break

            result = self.execute_line(raw_line)
            if result is None:
                continue

            if result.output:
                self._output_fn(result.output)

            if result.should_exit:
                break
