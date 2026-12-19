"""SEARCH 명령 핸들러 모듈."""

from mini_git.cli.OutputFormatter import OutputFormatter
from mini_git.core.Repository import Repository
from mini_git.exception.InvalidArgsError import InvalidArgsError
from mini_git.interface.CommandHandler import CommandHandler
from mini_git.model.CommandRequest import CommandRequest
from mini_git.model.CommandResult import CommandResult


class SearchCommand(CommandHandler):
    """SEARCH <keyword> 및 SEARCH --author=<name> 명령을 처리한다."""

    def __init__(self, repository: Repository, formatter: OutputFormatter) -> None:
        """저장소와 출력 포맷터를 주입받는다."""
        self._repository = repository
        self._formatter = formatter

    @property
    def name(self) -> str:
        """명령어 식별자 'SEARCH'를 반환한다."""
        return "SEARCH"

    def execute(self, request: CommandRequest) -> CommandResult:
        """옵션 또는 위치 인자에 따라 작성자 역색인 또는 키워드 역색인으로 검색한다."""
        if request.options and request.args:
            raise InvalidArgsError("Usage: SEARCH <keyword> | SEARCH --author=<name>")

        if request.options:
            if set(request.options.keys()) != {"author"}:
                raise InvalidArgsError("Usage: SEARCH --author=<name>")
            author = request.options["author"].strip()
            if not author:
                raise InvalidArgsError("Usage: SEARCH --author=<name>")
            commits = self._repository.search_by_author(author)
            return CommandResult(output=self._formatter.format_search_results(commits))

        if len(request.args) != 1 or not request.args[0].strip():
            raise InvalidArgsError("Usage: SEARCH <keyword> | SEARCH --author=<name>")

        keyword = request.args[0].strip()
        commits = self._repository.search_by_keyword(keyword)
        return CommandResult(output=self._formatter.format_search_results(commits))
