"""TODOアイテムのデータモデル。

このモジュールはTODOアイテムを表すデータクラスを提供する。
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

import uuid


def _generate_id() -> str:
    """一意のIDを生成する。

    Returns:
        8文字の一意なID文字列
    """
    return str(uuid.uuid4())[:8]


def _default_tags() -> List[str]:
    """デフォルトのタグリストを生成する。

    Returns:
        空のタグリスト
    """
    return []


@dataclass
class TodoItem:
    """TODOアイテムを表すデータクラス。

    Attributes:
        title: タスクのタイトル
        id: 一意のID
        description: タスクの説明
        completed: 完了フラグ
        priority: 優先度（高/中/低）
        category: カテゴリ
        created_at: 作成日時
        completed_at: 完了日時
        due_date: 期限日時
        recurrence: 繰り返し設定（none/daily/weekly/monthly）
        tags: タグのリスト
        progress: 進捗率（0-100%）
    """

    title: str
    id: str = field(default_factory=_generate_id)
    description: str = ""
    completed: bool = False
    priority: str = "中"
    category: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    due_date: Optional[datetime] = None
    recurrence: str = "none"
    tags: List[str] = field(default_factory=_default_tags)
    progress: int = 0

    def mark_complete(self) -> None:
        """タスクを完了状態にする。

        Returns:
            None
        """
        self.completed = True
        self.completed_at = datetime.now()

    def mark_incomplete(self) -> None:
        """タスクを未完了状態に戻す。

        Returns:
            None
        """
        self.completed = False
        self.completed_at = None

    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換する。

        Returns:
            TODOアイテムの辞書表現
        """
        completed_at_str = None
        if self.completed_at is not None:
            completed_at_str = self.completed_at.isoformat()
        due_date_str = None
        if self.due_date is not None:
            due_date_str = self.due_date.isoformat()
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "priority": self.priority,
            "category": self.category,
            "created_at": self.created_at.isoformat(),
            "completed_at": completed_at_str,
            "due_date": due_date_str,
            "recurrence": self.recurrence,
            "tags": self.tags,
            "progress": self.progress
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TodoItem":
        """辞書からTodoItemを生成する。

        Args:
            data: TODOアイテムの辞書表現

        Returns:
            生成されたTodoItemインスタンス
        """
        tags_data = data.get("tags", [])
        tags = []
        for tag in tags_data:
            tags.append(tag)

        item = cls(
            title=data["title"],
            id=data["id"],
            description=data.get("description", ""),
            completed=data.get("completed", False),
            priority=data.get("priority", "中"),
            category=data.get("category", ""),
            recurrence=data.get("recurrence", "none"),
            tags=tags,
            progress=data.get("progress", 0)
        )
        item.created_at = datetime.fromisoformat(data["created_at"])
        completed_at = data.get("completed_at")
        if completed_at is not None:
            item.completed_at = datetime.fromisoformat(completed_at)
        due_date = data.get("due_date")
        if due_date is not None:
            item.due_date = datetime.fromisoformat(due_date)
        return item

    def __str__(self) -> str:
        """文字列表現を返す。

        Returns:
            フォーマットされた文字列
        """
        if self.completed:
            status = "[x]"
        else:
            status = "[ ]"
        base_str = "{} [{}] {}: {}".format(status, self.priority, self.id, self.title)

        suffix_parts = []
        if self.due_date is not None:
            due_str = self.due_date.strftime("%Y-%m-%d")
            suffix_parts.append("期限: {}".format(due_str))
        if self.recurrence != "none":
            suffix_parts.append("繰り返し: {}".format(self.recurrence))
        if self.tags:
            tags_str = ", ".join(self.tags)
            suffix_parts.append("タグ: {}".format(tags_str))
        if self.progress > 0:
            suffix_parts.append("進捗: {}%".format(self.progress))

        if suffix_parts:
            suffix = ", ".join(suffix_parts)
            return "{} ({})".format(base_str, suffix)
        return base_str
