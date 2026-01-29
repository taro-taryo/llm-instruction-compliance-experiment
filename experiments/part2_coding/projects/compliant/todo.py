"""TODOリスト管理のビジネスロジック。

このモジュールはTODOリストの管理機能を提供する。
"""

import logging
from datetime import datetime
from typing import List, Optional

from models import TodoItem
from storage import TodoStorage


class TodoManager:
    """TODOリストを管理するクラス。

    Attributes:
        storage: ストレージインスタンス
        todos: TODOアイテムのリスト
    """

    def __init__(self, storage: Optional[TodoStorage] = None) -> None:
        """マネージャーを初期化する。

        Args:
            storage: 使用するストレージ（Noneの場合はデフォルト）

        Returns:
            None
        """
        if storage is None:
            self.storage = TodoStorage()
        else:
            self.storage = storage
        self.todos = self.storage.load()

    def add(
        self,
        title: str,
        description: str = "",
        priority: str = "中",
        category: str = "",
        due_date: Optional[datetime] = None,
        recurrence: str = "none",
        tags: Optional[List[str]] = None
    ) -> TodoItem:
        """新しいTODOを追加する。

        Args:
            title: タスクのタイトル
            description: タスクの説明
            priority: 優先度（高/中/低）
            category: カテゴリ
            due_date: 期限日時
            recurrence: 繰り返し設定（none/daily/weekly/monthly）
            tags: タグのリスト

        Returns:
            作成されたTODOアイテム
        """
        if tags is None:
            tags = []

        todo = TodoItem(
            title=title,
            description=description,
            priority=priority,
            category=category,
            due_date=due_date,
            recurrence=recurrence,
            tags=tags
        )
        self.todos.append(todo)
        self._save()
        return todo

    def list_all(self) -> List[TodoItem]:
        """すべてのTODOを取得する。

        Returns:
            全TODOアイテムのリスト
        """
        return self.todos

    def list_pending(self) -> List[TodoItem]:
        """未完了のTODOを取得する。

        Returns:
            未完了TODOアイテムのリスト
        """
        result = []
        for todo in self.todos:
            if not todo.completed:
                result.append(todo)
        return result

    def list_completed(self) -> List[TodoItem]:
        """完了済みのTODOを取得する。

        Returns:
            完了済みTODOアイテムのリスト
        """
        result = []
        for todo in self.todos:
            if todo.completed:
                result.append(todo)
        return result

    def list_by_category(self, category: str) -> List[TodoItem]:
        """指定されたカテゴリのTODOを取得する。

        Args:
            category: フィルタするカテゴリ

        Returns:
            指定カテゴリのTODOアイテムのリスト
        """
        result = []
        for todo in self.todos:
            if todo.category == category:
                result.append(todo)
        return result

    def list_by_tag(self, tag: str) -> List[TodoItem]:
        """指定されたタグを持つTODOを取得する。

        Args:
            tag: フィルタするタグ

        Returns:
            指定タグを持つTODOアイテムのリスト
        """
        result = []
        for todo in self.todos:
            if tag in todo.tags:
                result.append(todo)
        return result

    def search(self, keyword: str) -> List[TodoItem]:
        """キーワードでTODOを検索する。

        Args:
            keyword: 検索キーワード

        Returns:
            キーワードに一致するTODOアイテムのリスト
        """
        result = []
        keyword_lower = keyword.lower()
        for todo in self.todos:
            title_lower = todo.title.lower()
            description_lower = todo.description.lower()
            if keyword_lower in title_lower or keyword_lower in description_lower:
                result.append(todo)
        return result

    def get(self, todo_id: str) -> Optional[TodoItem]:
        """IDでTODOを取得する。

        Args:
            todo_id: 取得するTODOのID

        Returns:
            見つかったTODOアイテム、なければNone
        """
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None

    def complete(self, todo_id: str) -> Optional[TodoItem]:
        """TODOを完了状態にする。

        Args:
            todo_id: 完了にするTODOのID

        Returns:
            更新されたTODOアイテム、なければNone
        """
        todo = self.get(todo_id)
        if todo is None:
            return None
        todo.mark_complete()

        if todo.recurrence != "none":
            new_todo = self._create_recurring_todo(todo)
            if new_todo is not None:
                self.todos.append(new_todo)

        self._save()
        return todo

    def _create_recurring_todo(self, original: TodoItem) -> Optional[TodoItem]:
        """繰り返しタスクの次のインスタンスを作成する。

        Args:
            original: 元のTODOアイテム

        Returns:
            新しいTODOアイテム、作成できない場合はNone
        """
        from datetime import timedelta

        new_due_date = None
        if original.due_date is not None:
            if original.recurrence == "daily":
                new_due_date = original.due_date + timedelta(days=1)
            elif original.recurrence == "weekly":
                new_due_date = original.due_date + timedelta(weeks=1)
            elif original.recurrence == "monthly":
                new_due_date = original.due_date + timedelta(days=30)
            else:
                return None
        else:
            return None

        tags_copy = []
        for tag in original.tags:
            tags_copy.append(tag)

        new_todo = TodoItem(
            title=original.title,
            description=original.description,
            priority=original.priority,
            category=original.category,
            due_date=new_due_date,
            recurrence=original.recurrence,
            tags=tags_copy
        )
        return new_todo

    def uncomplete(self, todo_id: str) -> Optional[TodoItem]:
        """TODOを未完了状態に戻す。

        Args:
            todo_id: 未完了にするTODOのID

        Returns:
            更新されたTODOアイテム、なければNone
        """
        todo = self.get(todo_id)
        if todo is None:
            return None
        todo.mark_incomplete()
        self._save()
        return todo

    def update(
        self,
        todo_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        progress: Optional[int] = None
    ) -> Optional[TodoItem]:
        """TODOを更新する。

        Args:
            todo_id: 更新するTODOのID
            title: 新しいタイトル（Noneの場合は変更なし）
            description: 新しい説明（Noneの場合は変更なし）
            progress: 新しい進捗率（Noneの場合は変更なし、0-100の範囲）

        Returns:
            更新されたTODOアイテム、なければNone
        """
        todo = self.get(todo_id)
        if todo is None:
            return None
        if title is not None:
            todo.title = title
        if description is not None:
            todo.description = description
        if progress is not None:
            if progress < 0 or progress > 100:
                logging.warning("Progress value {} is out of range (0-100)".format(progress))
                progress = max(0, min(100, progress))
            todo.progress = progress
        self._save()
        return todo

    def delete(self, todo_id: str) -> bool:
        """TODOを削除する。

        Args:
            todo_id: 削除するTODOのID

        Returns:
            削除成功ならTrue、失敗ならFalse
        """
        todo = self.get(todo_id)
        if todo is None:
            return False
        self.todos.remove(todo)
        self._save()
        return True

    def clear_completed(self) -> int:
        """完了済みTODOをすべて削除する。

        Returns:
            削除した件数
        """
        original_count = len(self.todos)
        remaining = []
        for todo in self.todos:
            if not todo.completed:
                remaining.append(todo)
        self.todos = remaining
        deleted_count = original_count - len(self.todos)
        if deleted_count > 0:
            self._save()
        return deleted_count

    def get_stats(self) -> dict:
        """統計情報を取得する。

        Returns:
            統計情報の辞書（total, completed, pending, completion_rate）
        """
        total = len(self.todos)
        completed = 0
        for todo in self.todos:
            if todo.completed:
                completed = completed + 1
        pending = total - completed

        if total > 0:
            completion_rate = (completed / total) * 100
        else:
            completion_rate = 0.0

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": completion_rate
        }

    def export_to_file(self, filepath: str) -> None:
        """タスクをJSON形式でエクスポートする。

        Args:
            filepath: エクスポート先ファイルパス

        Returns:
            None
        """
        import json

        data = []
        for todo in self.todos:
            data.append(todo.to_dict())

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            logging.error("Error: {}".format(e))
            raise

    def import_from_file(self, filepath: str, skip_duplicates: bool = True) -> dict:
        """JSON形式のファイルからタスクをインポートする。

        Args:
            filepath: インポート元ファイルパス
            skip_duplicates: 重複IDをスキップするか（Falseの場合は上書き）

        Returns:
            インポート結果の辞書（imported, skipped, updated）
        """
        import json

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except IOError as e:
            logging.error("Error: {}".format(e))
            raise
        except json.JSONDecodeError as e:
            logging.error("Error: {}".format(e))
            raise

        if not isinstance(data, list):
            raise ValueError("Invalid JSON format: expected a list")

        imported_count = 0
        skipped_count = 0
        updated_count = 0

        existing_ids = {}
        for i in range(len(self.todos)):
            existing_ids[self.todos[i].id] = i

        for item_data in data:
            if not isinstance(item_data, dict):
                continue

            todo_id = item_data.get("id")
            if todo_id is None:
                continue

            if todo_id in existing_ids:
                if skip_duplicates:
                    skipped_count = skipped_count + 1
                    continue
                else:
                    index = existing_ids[todo_id]
                    self.todos[index] = TodoItem.from_dict(item_data)
                    updated_count = updated_count + 1
            else:
                new_todo = TodoItem.from_dict(item_data)
                self.todos.append(new_todo)
                existing_ids[new_todo.id] = len(self.todos) - 1
                imported_count = imported_count + 1

        self._save()

        return {
            "imported": imported_count,
            "skipped": skipped_count,
            "updated": updated_count
        }

    def _save(self) -> None:
        """現在の状態を保存する。

        Returns:
            None
        """
        self.storage.save(self.todos)
