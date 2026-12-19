"""도메인 결과를 CLI 출력 문자열로 변환하는 포맷터 모듈."""

from mini_git.model.Commit import Commit


class OutputFormatter:
    """Mini Git 실행 결과를 사용자 친화적인 텍스트로 포맷팅한다."""

    TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

    def format_init(self, branch_name: str, user_name: str) -> str:
        """저장소 초기화 결과를 포맷팅한다."""
        return (
            "Initialized repository.\n"
            f"Current branch: {branch_name}\n"
            f"Current user: {user_name}"
        )

    def format_branch_created(self, branch_name: str) -> str:
        """브랜치 생성 완료 메시지를 포맷팅한다."""
        return f"Created branch: {branch_name}"

    def format_branch_switched(self, branch_name: str) -> str:
        """브랜치 전환 완료 메시지를 포맷팅한다."""
        return f"Switched to branch: {branch_name}"

    def format_commit_created(self, branch_name: str, commit: Commit) -> str:
        """새 커밋 생성 결과(브랜치, 해시, 메시지)를 포맷팅한다."""
        return f"[{branch_name} {commit.hash}] {commit.message}"

    def format_log(
        self,
        commits: list[Commit],
        branch_refs: dict[str, list[str]] | None = None,
        head_branch: str | None = None,
    ) -> str:
        """커밋 목록을 해시, 작성자, 시각, 메시지, 브랜치 참조 정보와 함께 포맷팅한다."""
        if not commits:
            return "No commits yet."

        lines: list[str] = []
        for commit in commits:
            formatted_time = commit.timestamp.strftime(self.TIMESTAMP_FORMAT)
            ref_suffix = self._format_ref_suffix(commit.hash, branch_refs, head_branch)
            lines.append(
                f"commit {commit.hash} ({commit.author}, {formatted_time}){ref_suffix}"
            )
            lines.append(commit.message)

        return "\n".join(lines)

    def format_path(self, path: list[str] | None) -> str:
        """두 커밋 간 최단 경로를 포맷팅하며 경로가 없으면 'No path'를 반환한다."""
        if path is None:
            return "No path"
        return f"Path: {' -> '.join(path)}"

    def format_ancestors(self, commit_hash: str, ancestors: list[Commit]) -> str:
        """특정 커밋의 모든 도달 가능한 조상 커밋 목록을 포맷팅한다."""
        if not ancestors:
            return f"No ancestors for {commit_hash}."

        header = f"Ancestors of {commit_hash} ({len(ancestors)}):"
        items = [
            (
                f"- {ancestor.hash} "
                f"({ancestor.author}, {ancestor.timestamp.strftime(self.TIMESTAMP_FORMAT)}): "
                f"{ancestor.message}"
            )
            for ancestor in ancestors
        ]
        return "\n".join([header, *items])

    def format_search_results(self, commits: list[Commit]) -> str:
        """키워드 또는 작성자 역색인 검색 결과를 포맷팅한다."""
        count = len(commits)
        if count == 0:
            return "Found 0 commits."

        label = "commit" if count == 1 else "commits"
        lines = [f"Found {count} {label}:", ""]
        for commit in commits:
            formatted_time = commit.timestamp.strftime(self.TIMESTAMP_FORMAT)
            lines.append(
                f"- {commit.hash}: {commit.message} ({commit.author}, {formatted_time})"
            )
        return "\n".join(lines)

    @staticmethod
    def _format_ref_suffix(
        commit_hash: str,
        branch_refs: dict[str, list[str]] | None,
        head_branch: str | None,
    ) -> str:
        """커밋에 연결된 브랜치 라벨(예: ' [HEAD -> main, feature]')을 생성한다."""
        if not branch_refs or commit_hash not in branch_refs:
            return ""

        labels: list[str] = []
        for branch_name in branch_refs[commit_hash]:
            if branch_name == head_branch:
                labels.append(f"HEAD -> {branch_name}")
            else:
                labels.append(branch_name)
        return f" [{', '.join(labels)}]"
