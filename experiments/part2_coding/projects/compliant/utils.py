"""ユーティリティ関数群。

このモジュールはTODOアプリで使用するユーティリティ関数を提供する。
"""

import logging
from datetime import datetime
from typing import Dict, List

from models import TodoItem

# ANSIカラーコード定数
COLOR_RED = "\033[91m"
COLOR_RESET = "\033[0m"


def is_overdue(todo: TodoItem) -> bool:
    """タスクが期限切れかどうかを判定する。

    Args:
        todo: 判定対象のTODOアイテム

    Returns:
        期限切れの場合True、それ以外はFalse
    """
    if todo.completed:
        return False
    if todo.due_date is None:
        return False
    now = datetime.now()
    if todo.due_date < now:
        return True
    return False


def colorize_if_overdue(text: str, todo: TodoItem) -> str:
    """期限切れの場合、テキストを赤色にする。

    Args:
        text: カラー化対象のテキスト
        todo: TODOアイテム

    Returns:
        カラー化されたテキスト
    """
    if is_overdue(todo):
        return "{}{}{}".format(COLOR_RED, text, COLOR_RESET)
    return text


def is_due_today(todo: TodoItem) -> bool:
    """タスクの期限が今日かどうかを判定する。

    Args:
        todo: 判定対象のTODOアイテム

    Returns:
        期限が今日の場合True、それ以外はFalse
    """
    if todo.due_date is None:
        return False
    now = datetime.now()
    if todo.due_date.year == now.year and todo.due_date.month == now.month and todo.due_date.day == now.day:
        return True
    return False


def format_datetime(dt: datetime) -> str:
    """日時を読みやすい形式にフォーマットする。

    Args:
        dt: フォーマット対象の日時

    Returns:
        フォーマットされた日時文字列
    """
    return dt.strftime("%Y-%m-%d %H:%M")


def format_todo_detail(todo: TodoItem) -> str:
    """TODOアイテムを詳細表示用にフォーマットする。

    Args:
        todo: フォーマット対象のTODOアイテム

    Returns:
        詳細表示用の文字列
    """
    lines = []
    if todo.completed:
        status = "完了"
    else:
        status = "未完了"
    lines.append("ID: {}".format(todo.id))
    lines.append("タイトル: {}".format(todo.title))
    lines.append("状態: {}".format(status))
    lines.append("作成日時: {}".format(format_datetime(todo.created_at)))

    if todo.description:
        lines.append("説明: {}".format(todo.description))

    if todo.completed_at is not None:
        lines.append("完了日時: {}".format(format_datetime(todo.completed_at)))

    return "\n".join(lines)


def filter_by_keyword(todos: List[TodoItem], keyword: str) -> List[TodoItem]:
    """キーワードでTODOをフィルタする。

    Args:
        todos: フィルタ対象のTODOリスト
        keyword: 検索キーワード

    Returns:
        キーワードにマッチしたTODOリスト
    """
    keyword_lower = keyword.lower()
    result = []
    for todo in todos:
        if keyword_lower in todo.title.lower():
            result.append(todo)
        elif keyword_lower in todo.description.lower():
            result.append(todo)
    return result


def count_stats(todos: List[TodoItem]) -> Dict[str, object]:
    """TODOリストの統計を計算する。

    Args:
        todos: 統計対象のTODOリスト

    Returns:
        統計情報の辞書（total, completed, pending, completion_rate）
    """
    total = len(todos)
    completed = 0
    for t in todos:
        if t.completed:
            completed = completed + 1
    pending = total - completed

    completion_rate = 0.0
    if total > 0:
        completion_rate = completed / total * 100

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "completion_rate": completion_rate
    }
