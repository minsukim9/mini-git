"""Repository 및 MiniGitCLI 통합 테스트 모듈."""

import unittest

from main import create_app
from mini_git.cli.CommandParser import CommandParser
from mini_git.core.CommitGraph import CommitGraph
from mini_git.core.CommitGraphAnalyzer import CommitGraphAnalyzer
from mini_git.core.InvertedCommitIndex import InvertedCommitIndex
from mini_git.core.MergeSorter import MergeSorter
from mini_git.core.Repository import Repository
from mini_git.core.Sha256HashGenerator import Sha256HashGenerator
from mini_git.exception.InvalidArgsError import InvalidArgsError
from tests.FakeClock import FakeClock


class RepositoryAndCLIIntegrationTest(unittest.TestCase):
    """전체 CLI 명령 흐름, 브랜치 분기, 정렬, 검색 및 오류 처리를 통합 검증한다."""

    def test_full_cli_workflow_and_error_cases(self) -> None:
        """초기화부터 브랜치, 커밋, 로그, 최단 경로, 조상, 검색, 종료까지 일괄 검증한다."""
        app = create_app(clock=FakeClock())

        # 초기화 전 명령 실행 시 안내 오류 반환 확인
        res = app.execute_line('COMMIT "Before init"')
        assert res is not None
        self.assertIn("Repository not initialized", res.output)

        # 소문자 명령 및 공백 포함 사용자명 초기화
        res = app.execute_line('init "Alice Kim"')
        assert res is not None
        self.assertIn("Current branch: main", res.output)
        self.assertIn("Current user: Alice Kim", res.output)

        # main 브랜치 첫 커밋
        c1_res = app.execute_line('COMMIT "Initial commit"')
        assert c1_res is not None
        c1_hash = c1_res.output.split()[1].rstrip("]")

        # feature 브랜치 생성, 중복 생성 오류, 미존재 브랜치 전환 오류, 정상 전환
        res = app.execute_line("branch feature")
        assert res is not None
        self.assertEqual(res.output, "Created branch: feature")

        res = app.execute_line("BRANCH feature")
        assert res is not None
        self.assertEqual(res.output, "Branch already exists: feature")

        res = app.execute_line("SWITCH unknown")
        assert res is not None
        self.assertEqual(res.output, "Unknown branch: unknown")

        res = app.execute_line("switch feature")
        assert res is not None
        self.assertEqual(res.output, "Switched to branch: feature")

        c2_res = app.execute_line('commit "Add login feature"')
        assert c2_res is not None
        c2_hash = c2_res.output.split()[1].rstrip("]")

        # main 브랜치로 복귀 후 분기 커밋 생성
        app.execute_line("SWITCH main")
        c3_res = app.execute_line('COMMIT "Add payment feature"')
        assert c3_res is not None
        c3_hash = c3_res.output.split()[1].rstrip("]")

        # LOG: 부모가 자식보다 먼저 출력되는지 검증
        log_res = app.execute_line("log")
        assert log_res is not None
        self.assertLess(log_res.output.index(c1_hash), log_res.output.index(c2_hash))
        self.assertLess(log_res.output.index(c1_hash), log_res.output.index(c3_hash))

        # LOG --sort-by=date / author / 잘못된 기준 검증
        date_log = app.execute_line("LOG --sort-by=date")
        assert date_log is not None
        self.assertLess(date_log.output.index(c1_hash), date_log.output.index(c2_hash))
        self.assertLess(date_log.output.index(c2_hash), date_log.output.index(c3_hash))

        author_log = app.execute_line("log --sort-by=author")
        assert author_log is not None
        self.assertIn("Alice Kim", author_log.output)

        bad_sort = app.execute_line("LOG --sort-by=hash")
        assert bad_sort is not None
        self.assertTrue(bad_sort.output.startswith("Invalid args"))

        # PATH: 브랜치를 가로지르는 무방향 최단 경로(c2 -> c1 -> c3) 검증
        path_res = app.execute_line(f"PATH {c2_hash} {c3_hash}")
        assert path_res is not None
        self.assertEqual(path_res.output, f"Path: {c2_hash} -> {c1_hash} -> {c3_hash}")

        unknown_path = app.execute_line(f"PATH {c1_hash} deadbeef")
        assert unknown_path is not None
        self.assertEqual(unknown_path.output, "Unknown commit: deadbeef")

        # ANCESTORS 검증
        anc_res = app.execute_line(f"ANCESTORS {c3_hash}")
        assert anc_res is not None
        self.assertIn(c1_hash, anc_res.output)
        self.assertNotIn(c2_hash, anc_res.output)

        root_anc = app.execute_line(f"ANCESTORS {c1_hash}")
        assert root_anc is not None
        self.assertIn("No ancestors", root_anc.output)

        # SEARCH 키워드 및 작성자 검색 검증
        search_kw = app.execute_line('search "login"')
        assert search_kw is not None
        self.assertIn("Found 1 commit:", search_kw.output)
        self.assertIn(c2_hash, search_kw.output)

        search_author = app.execute_line('SEARCH --author="Alice Kim"')
        assert search_author is not None
        self.assertIn("Found 3 commits:", search_author.output)

        # quit 종료 명령 검증
        exit_res = app.execute_line("quit")
        assert exit_res is not None
        self.assertTrue(exit_res.should_exit)

    def test_disconnected_branches_return_no_path(self) -> None:
        """첫 커밋 이전 분기된 독립 루트 커밋 간에는 'No path'를 출력한다."""
        app = create_app(clock=FakeClock())
        app.execute_line("INIT Alice")
        app.execute_line("BRANCH orphan")

        c1_res = app.execute_line('COMMIT "Main root"')
        assert c1_res is not None
        c1_hash = c1_res.output.split()[1].rstrip("]")

        app.execute_line("SWITCH orphan")
        c2_res = app.execute_line('COMMIT "Orphan root"')
        assert c2_res is not None
        c2_hash = c2_res.output.split()[1].rstrip("]")

        path_res = app.execute_line(f"PATH {c1_hash} {c2_hash}")
        assert path_res is not None
        self.assertEqual(path_res.output, "No path")

    def test_log_sort_by_author_with_multiple_authors(self) -> None:
        """다중 작성자 환경에서 --sort-by=author 정렬 순서와 안정성을 검증한다."""
        sorter: MergeSorter[object] = MergeSorter()
        repo = Repository(
            graph=CommitGraph(),
            analyzer=CommitGraphAnalyzer(sorter=sorter),
            index=InvertedCommitIndex(),
            hash_generator=Sha256HashGenerator(),
            sorter=sorter,
            clock=FakeClock(),
        )
        repo.init("Charlie")
        c1 = repo.commit("First", author="Charlie")
        c2 = repo.commit("Second", author="Alice")
        c3 = repo.commit("Third", author="Bob")
        c4 = repo.commit("Fourth", author="Alice")

        by_author = repo.log(sort_by="author")
        self.assertEqual(
            [c.hash for c in by_author],
            [c2.hash, c4.hash, c3.hash, c1.hash],
        )

    def test_parser_invalid_syntax(self) -> None:
        """닫히지 않은 따옴표 및 잘못된 옵션 형식에 대해 InvalidArgsError를 발생시킨다."""
        parser = CommandParser()
        with self.assertRaises(InvalidArgsError):
            parser.parse('COMMIT "unclosed quote')
        with self.assertRaises(InvalidArgsError):
            parser.parse("LOG --sort-by")
        with self.assertRaises(InvalidArgsError):
            parser.parse("LOG --=date")

    def test_quoted_commit_message_starting_with_double_hyphen_is_positional(self) -> None:
        """따옴표로 묶은 -- 시작 커밋 메시지를 옵션이 아닌 위치 인자로 처리한다."""
        app = create_app(clock=FakeClock())
        app.execute_line("INIT Alice")

        result = app.execute_line('COMMIT "--fix=login parser"')

        assert result is not None
        self.assertIn("--fix=login parser", result.output)
        search_result = app.execute_line('SEARCH "--fix=login parser"')
        assert search_result is not None
        self.assertIn("Found 1 commit:", search_result.output)

    def test_quoted_search_value_matching_option_name_is_positional(self) -> None:
        """바깥쪽 따옴표로 묶인 실제 옵션 형태의 검색어를 위치 인자로 유지한다."""
        parser = CommandParser()

        keyword_request = parser.parse('SEARCH "--author=Alice"')
        author_request = parser.parse('SEARCH --author="Alice Kim"')

        assert keyword_request is not None
        assert author_request is not None
        self.assertEqual(keyword_request.args, ("--author=Alice",))
        self.assertEqual(keyword_request.options, {})
        self.assertEqual(author_request.args, ())
        self.assertEqual(author_request.options, {"author": "Alice Kim"})
