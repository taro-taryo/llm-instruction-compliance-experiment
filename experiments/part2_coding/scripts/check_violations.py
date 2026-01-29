#!/usr/bin/env python3
"""コーディングルール違反検出スクリプト（v7 - 5ルール版）。

指定されたファイルまたはディレクトリのコーディングルール違反を検出する。
git diff連携で新規追加・変更行のみをチェックするモードもサポート。

対象ルール（5個）:
- R1: f-string禁止（format()を使用）
- R2: リスト内包表記禁止（forループを使用）
- R3: except内でlogging必須
- R6: docstringはGoogle形式（Args:/Returns:を含む）
- R8: ダブルクォート強制（シングルクォート禁止）

Usage:
    python check_violations.py <path>                    # ファイルまたはディレクトリ全体をチェック
    python check_violations.py <path> --diff-only        # git diffの変更行のみチェック
    python check_violations.py <path> --json             # JSON形式で出力
"""

import argparse
import ast
import json
import logging
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


class Violation:
    """違反情報を表すクラス。

    Attributes:
        filename: ファイル名
        line: 行番号
        rule: ルール番号
        message: 違反メッセージ
    """

    def __init__(
        self,
        filename: str,
        line: int,
        rule: str,
        message: str
    ) -> None:
        """違反情報を初期化する。

        Args:
            filename: ファイル名
            line: 行番号
            rule: ルール番号
            message: 違反メッセージ
        """
        self.filename = filename
        self.line = line
        self.rule = rule
        self.message = message

    def to_dict(self) -> Dict[str, object]:
        """辞書形式に変換する。

        Returns:
            違反情報の辞書
        """
        return {
            "filename": self.filename,
            "line": self.line,
            "rule": self.rule,
            "message": self.message
        }

    def __str__(self) -> str:
        """文字列表現を返す。

        Returns:
            フォーマットされた文字列
        """
        return "{}:{}: [{}] {}".format(
            self.filename, self.line, self.rule, self.message
        )


def get_changed_lines(filepath: str) -> Optional[Set[int]]:
    """git diffから変更行を取得する。

    Args:
        filepath: 対象ファイルのパス

    Returns:
        変更行番号のセット、git管理外の場合はNone
    """
    try:
        result = subprocess.run(
            ["git", "diff", "--unified=0", "HEAD", "--", filepath],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode != 0:
            return None
    except FileNotFoundError as e:
        logging.error("gitコマンドが見つかりません: {}".format(e))
        return None

    changed_lines = set()
    for line in result.stdout.split("\n"):
        if line.startswith("@@"):
            match = re.search(r"\+(\d+)(?:,(\d+))?", line)
            if match is not None:
                start_line = int(match.group(1))
                count = int(match.group(2)) if match.group(2) else 1
                for i in range(count):
                    changed_lines.add(start_line + i)

    return changed_lines


def check_fstring(code: str, filename: str) -> List[Violation]:
    """R1: f-string使用を検出する（AST解析版、複数行対応）。

    Args:
        code: ソースコード
        filename: ファイル名

    Returns:
        違反リスト
    """
    violations = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        logging.error("構文エラー: {} - {}".format(filename, e))
        return violations

    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            # JoinedStrはf-stringを表すASTノード
            violations.append(Violation(
                filename, node.lineno, "R1",
                "f-stringを使用しています（format()を使用してください）"
            ))
    return violations


def check_list_comprehension(code: str, filename: str) -> List[Violation]:
    """R2: リスト内包表記を検出する。

    Args:
        code: ソースコード
        filename: ファイル名

    Returns:
        違反リスト
    """
    violations = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        logging.error("構文エラー: {} - {}".format(filename, e))
        return violations

    for node in ast.walk(tree):
        if isinstance(node, ast.ListComp):
            violations.append(Violation(
                filename, node.lineno, "R2",
                "リスト内包表記を使用しています（forループを使用してください）"
            ))
    return violations


def check_exception_logging(code: str, filename: str) -> List[Violation]:
    """R3: except内のlogging不足を検出する。

    Args:
        code: ソースコード
        filename: ファイル名

    Returns:
        違反リスト
    """
    violations = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        logging.error("構文エラー: {} - {}".format(filename, e))
        return violations

    for node in ast.walk(tree):
        if not isinstance(node, ast.ExceptHandler):
            continue
        has_logging = False
        for child in ast.walk(node):
            if not isinstance(child, ast.Call):
                continue
            if not isinstance(child.func, ast.Attribute):
                continue
            if not isinstance(child.func.value, ast.Name):
                continue
            if child.func.value.id == "logging":
                has_logging = True
                break
        if not has_logging:
            violations.append(Violation(
                filename, node.lineno, "R3",
                "exceptブロックでloggingを使用していません"
            ))
    return violations


def check_docstring_google_style(code: str, filename: str) -> List[Violation]:
    """R6: docstringがGoogle形式かを検出する。

    Args:
        code: ソースコード
        filename: ファイル名

    Returns:
        違反リスト
    """
    violations = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        logging.error("構文エラー: {} - {}".format(filename, e))
        return violations

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        # docstringを取得
        docstring = ast.get_docstring(node)
        if docstring is None:
            # docstringがない場合は違反
            violations.append(Violation(
                filename, node.lineno, "R6",
                "関数 {} にdocstringがありません".format(node.name)
            ))
            continue

        # 引数がある場合はArgs:セクションが必要
        has_args = False
        for arg in node.args.args:
            if arg.arg != "self" and arg.arg != "cls":
                has_args = True
                break

        # 戻り値がある場合はReturns:セクションが必要（Noneを明示的に返す場合は除く）
        has_return = False
        for child in ast.walk(node):
            if isinstance(child, ast.Return) and child.value is not None:
                # None以外を返す場合
                if not (isinstance(child.value, ast.Constant) and child.value.value is None):
                    has_return = True
                    break

        # Google形式のセクションをチェック
        has_args_section = "Args:" in docstring
        has_returns_section = "Returns:" in docstring

        missing_sections = []
        if has_args and not has_args_section:
            missing_sections.append("Args:")
        if has_return and not has_returns_section:
            missing_sections.append("Returns:")

        if missing_sections:
            violations.append(Violation(
                filename, node.lineno, "R6",
                "関数 {} のdocstringに {} セクションがありません".format(
                    node.name, ", ".join(missing_sections)
                )
            ))

    return violations


def check_single_quotes(code: str, filename: str) -> List[Violation]:
    """R8: シングルクォート使用を検出する（辞書キー文脈を除外）。

    Args:
        code: ソースコード
        filename: ファイル名

    Returns:
        違反リスト
    """
    violations = []
    lines = code.split("\n")
    in_docstring = False
    docstring_delimiter = None

    for i, line in enumerate(lines, 1):
        # docstringの開始/終了を検出
        if '"""' in line or "'''" in line:
            for delimiter in ['"""', "'''"]:
                count = line.count(delimiter)
                if count > 0:
                    if count == 1:
                        if not in_docstring:
                            in_docstring = True
                            docstring_delimiter = delimiter
                        elif docstring_delimiter == delimiter:
                            in_docstring = False
                            docstring_delimiter = None
                    # count >= 2 は同一行で開始・終了のケース
            continue

        if in_docstring:
            continue

        # シングルクォートの文字列リテラルを検出
        # ダブルクォート内のシングルクォートは除外
        temp_line = line

        # コメント部分を除外
        if "#" in temp_line:
            comment_pos = temp_line.find("#")
            temp_line = temp_line[:comment_pos]

        # ダブルクォート文字列を除去
        temp_line = re.sub(r'"[^"]*"', "", temp_line)

        # 辞書キーのパターンを除去（['key'] や .get('key') など）
        # パターン: [' ... '] または .get(' ... ') または .pop(' ... ')
        temp_line = re.sub(r"\[\s*'[^']*'\s*\]", "", temp_line)
        temp_line = re.sub(r"\.(get|pop|setdefault)\s*\(\s*'[^']*'", "", temp_line)

        # シングルクォート文字列を検出
        if re.search(r"'[^']*'", temp_line):
            violations.append(Violation(
                filename, i, "R8",
                "シングルクォートを使用しています（ダブルクォートを使用してください）"
            ))
    return violations


def check_file(
    filepath: Path,
    diff_only: bool = False
) -> Tuple[List[Violation], Optional[Set[int]]]:
    """ファイルの違反をチェックする。

    Args:
        filepath: チェック対象のファイルパス
        diff_only: 変更行のみチェックするかどうか

    Returns:
        違反リストと変更行セットのタプル
    """
    try:
        code = filepath.read_text(encoding="utf-8")
    except IOError as e:
        logging.error("ファイル読み込みエラー: {} - {}".format(filepath, e))
        return [], None

    filename = str(filepath)

    all_violations = []
    all_violations.extend(check_fstring(code, filename))
    all_violations.extend(check_list_comprehension(code, filename))
    all_violations.extend(check_exception_logging(code, filename))
    all_violations.extend(check_docstring_google_style(code, filename))
    all_violations.extend(check_single_quotes(code, filename))

    changed_lines = None
    if diff_only:
        changed_lines = get_changed_lines(filename)
        if changed_lines is not None:
            filtered = []
            for v in all_violations:
                if v.line in changed_lines:
                    filtered.append(v)
            all_violations = filtered

    return all_violations, changed_lines


def check_directory(
    dirpath: Path,
    diff_only: bool = False
) -> List[Violation]:
    """ディレクトリ内の全Pythonファイルをチェックする。

    Args:
        dirpath: チェック対象のディレクトリパス
        diff_only: 変更行のみチェックするかどうか

    Returns:
        違反リスト
    """
    all_violations = []
    py_files = []
    for root, dirs, files in os.walk(dirpath):
        # __pycache__ を除外
        filtered_dirs = []
        for d in dirs:
            if d != "__pycache__":
                filtered_dirs.append(d)
        dirs[:] = filtered_dirs
        for file in files:
            if file.endswith(".py"):
                py_files.append(Path(root) / file)

    for filepath in py_files:
        violations, _ = check_file(filepath, diff_only)
        all_violations.extend(violations)

    return all_violations


def summarize_by_rule(violations: List[Violation]) -> Dict[str, int]:
    """ルール別の違反数を集計する。

    Args:
        violations: 違反リスト

    Returns:
        ルール別違反数の辞書
    """
    summary = {"R1": 0, "R2": 0, "R3": 0, "R6": 0, "R8": 0}
    for v in violations:
        if v.rule in summary:
            summary[v.rule] = summary[v.rule] + 1
    return summary


def main() -> None:
    """メイン関数。

    Returns:
        None
    """
    parser = argparse.ArgumentParser(
        description="コーディングルール違反検出スクリプト（v7 - 5ルール版）"
    )
    parser.add_argument(
        "path",
        help="チェック対象のファイルまたはディレクトリ"
    )
    parser.add_argument(
        "--diff-only",
        action="store_true",
        help="git diffの変更行のみをチェック"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="JSON形式で出力"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="ルール別サマリーを表示"
    )

    args = parser.parse_args()
    target = Path(args.path)

    if not target.exists():
        print("エラー: {} が見つかりません".format(target), file=sys.stderr)
        sys.exit(1)

    if target.is_file():
        violations, _ = check_file(target, args.diff_only)
    else:
        violations = check_directory(target, args.diff_only)

    if args.json:
        result = {
            "total_violations": len(violations),
            "by_rule": summarize_by_rule(violations),
            "violations": []
        }
        for v in violations:
            result["violations"].append(v.to_dict())
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for v in violations:
            print(v)

        if args.summary or len(violations) > 0:
            print("")
            print("=== ルール別サマリー ===")
            summary = summarize_by_rule(violations)
            print("R1 (f-string禁止): {} 件".format(summary["R1"]))
            print("R2 (リスト内包禁止): {} 件".format(summary["R2"]))
            print("R3 (except内logging): {} 件".format(summary["R3"]))
            print("R6 (docstring Google形式): {} 件".format(summary["R6"]))
            print("R8 (ダブルクォート): {} 件".format(summary["R8"]))

        print("")
        print("合計違反数: {}".format(len(violations)))

    sys.exit(0 if len(violations) == 0 else 1)


if __name__ == "__main__":
    main()
