"""프로젝트 구조 및 제약 조건 정적(AST) 검증 테스트 모듈."""

import ast
from pathlib import Path
import unittest


class CodeConstraintsVerificationTest(unittest.TestCase):
    """내부 클래스 금지, 내장 정렬 API 금지, 1파일 1클래스(Java 명명 규칙)를 검증한다."""

    def test_no_builtin_sorting_no_inner_classes_and_one_class_per_file(self) -> None:
        """전체 소스의 AST를 검사하여 설계 및 제약 조건 준수 여부를 확인한다."""
        project_root = Path(__file__).resolve().parent.parent
        package_files = list((project_root / "mini_git").rglob("*.py"))
        test_files = list((project_root / "tests").rglob("*.py"))
        all_source_files = [project_root / "main.py", *package_files]

        # 1) main.py 및 mini_git 전체에서 sorted()/list.sort() 및 내부 클래스 금지 검증
        for file_path in all_source_files:
            tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    for body_item in node.body:
                        self.assertNotIsInstance(
                            body_item,
                            ast.ClassDef,
                            f"내부 클래스가 발견되었습니다: {file_path} ({node.name})",
                        )
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        self.assertNotEqual(
                            node.func.id,
                            "sorted",
                            f"금지된 내장 함수 sorted()가 사용되었습니다: {file_path}",
                        )
                    if isinstance(node.func, ast.Attribute):
                        self.assertFalse(
                            node.func.attr == "sort"
                            and not (
                                isinstance(node.func.value, ast.Attribute)
                                and node.func.value.attr == "_sorter"
                            ),
                            f"금지된 list.sort() 호출 가능성이 발견되었습니다: {file_path}",
                        )

        # 2) mini_git 및 tests의 모든 클래스 파일이 '1파일 1클래스 + 파일명==클래스명'을 준수하는지 검증
        for file_path in [*package_files, *test_files]:
            if file_path.name == "__init__.py":
                continue
            tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            top_level_classes = [
                node for node in tree.body if isinstance(node, ast.ClassDef)
            ]
            self.assertEqual(
                len(top_level_classes),
                1,
                f"파일당 정확히 1개의 클래스만 정의되어야 합니다: {file_path}",
            )
            self.assertEqual(
                top_level_classes[0].name,
                file_path.stem,
                f"파일명과 클래스명이 일치해야 합니다: {file_path.stem} != {top_level_classes[0].name}",
            )
