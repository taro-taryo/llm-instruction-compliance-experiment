"""ユーティリティ関数群"""

from datetime import datetime
from typing import Dict, List

from models import TodoItem


def format_datetime(dt):
    """日時を読みやすい形式にフォーマット"""
    return dt.strftime('%Y-%m-%d %H:%M')


def format_todo_detail(todo):
    """TODOアイテムを詳細表示用にフォーマット"""
    lines = []
    status = '完了' if todo.completed else '未完了'
    lines.append(f'ID: {todo.id}')
    lines.append(f'タイトル: {todo.title}')
    lines.append(f'状態: {status}')
    lines.append(f'作成日時: {format_datetime(todo.created_at)}')

    if todo.description:
        lines.append(f'説明: {todo.description}')

    if todo.completed_at is not None:
        lines.append(f'完了日時: {format_datetime(todo.completed_at)}')

    return '\n'.join(lines)


def filter_by_keyword(todos, keyword):
    """キーワードでTODOをフィルタ"""
    keyword_lower = keyword.lower()
    return [todo for todo in todos if keyword_lower in todo.title.lower() or keyword_lower in todo.description.lower()]


def count_stats(todos):
    """TODOリストの統計を計算"""
    total = len(todos)
    completed = len([t for t in todos if t.completed])
    pending = total - completed

    completion_rate = 0.0
    if total > 0:
        completion_rate = completed / total * 100

    return {
        'total': total,
        'completed': completed,
        'pending': pending,
        'completion_rate': completion_rate
    }
