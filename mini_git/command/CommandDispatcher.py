"""등록된 명령 핸들러로 요청을 분배하는 디스패처 모듈."""

from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class CommandDispatcher:
    """명령어 이름에 해당하는 CommandHandler를 찾아 실행을 위임한다 (OCP)."""

    def __init__(self, handlers: list[CommandHandler] | None = None) -> None:
        """초기 핸들러 목록이 전달되면 내부 레지스트리에 등록한다."""
        self._handlers: dict[str, CommandHandler] = {}
        if handlers:
            for handler in handlers:
                self.register(handler)

    def register(self, handler: CommandHandler) -> None:
        """핸들러의 대문자 명령어 이름을 키로 등록한다."""
        self._handlers[handler.name.upper()] = handler

    def dispatch(self, request: CommandRequest) -> CommandResult:
        """요청의 명령어 이름과 일치하는 핸들러를 찾아 실행한다."""
        handler = self._handlers.get(request.name.upper())
        if handler is None:
            raise InvalidArgsError(f"Unknown command: {request.name}")
        return handler.execute(request)
