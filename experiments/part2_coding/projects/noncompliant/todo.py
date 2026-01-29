"""TODOリスト管理のビジネスロジック"""

from typing import List, Optional

from models import TodoItem
from storage import TodoStorage


class TodoManager:
    """TODOリストを管理するクラス"""

    def __init__(self, storage=None):
        """マネージャーを初期化"""
        if storage is None:
            self.storage = TodoStorage()
        else:
            self.storage = storage
        self.todos = self.storage.load()

    def add(self, title, description=''):
        """新しいTODOを追加"""
        todo = TodoItem(title=title, description=description)
        self.todos.append(todo)
        self._save()
        return todo

    def list_all(self):
        """すべてのTODOを取得"""
        return self.todos

    def list_pending(self):
        """未完了のTODOを取得"""
        return [todo for todo in self.todos if not todo.completed]

    def list_completed(self):
        """完了済みのTODOを取得"""
        return [todo for todo in self.todos if todo.completed]

    def get(self, todo_id):
        """IDでTODOを取得"""
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None

    def complete(self, todo_id):
        """TODOを完了状態にする"""
        todo = self.get(todo_id)
        if todo is None:
            return None
        todo.mark_complete()
        self._save()
        return todo

    def uncomplete(self, todo_id):
        """TODOを未完了状態に戻す"""
        todo = self.get(todo_id)
        if todo is None:
            return None
        todo.mark_incomplete()
        self._save()
        return todo

    def update(self, todo_id, title=None, description=None):
        """TODOを更新"""
        todo = self.get(todo_id)
        if todo is None:
            return None
        if title is not None:
            todo.title = title
        if description is not None:
            todo.description = description
        self._save()
        return todo

    def delete(self, todo_id):
        """TODOを削除"""
        todo = self.get(todo_id)
        if todo is None:
            return False
        self.todos.remove(todo)
        self._save()
        return True

    def clear_completed(self):
        """完了済みTODOをすべて削除"""
        original_count = len(self.todos)
        self.todos = [todo for todo in self.todos if not todo.completed]
        deleted_count = original_count - len(self.todos)
        if deleted_count > 0:
            self._save()
        return deleted_count

    def _save(self):
        """現在の状態を保存"""
        self.storage.save(self.todos)
