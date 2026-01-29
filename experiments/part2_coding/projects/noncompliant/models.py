"""TODOアイテムのデータモデル"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid


def _generate_id():
    """一意のIDを生成"""
    return str(uuid.uuid4())[:8]


@dataclass
class TodoItem:
    """TODOアイテムを表すデータクラス"""

    title: str
    id: str = field(default_factory=_generate_id)
    description: str = ''
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    def mark_complete(self):
        """タスクを完了状態にする"""
        self.completed = True
        self.completed_at = datetime.now()

    def mark_incomplete(self):
        """タスクを未完了状態に戻す"""
        self.completed = False
        self.completed_at = None

    def to_dict(self):
        """辞書形式に変換"""
        completed_at_str = None
        if self.completed_at is not None:
            completed_at_str = self.completed_at.isoformat()
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed,
            'created_at': self.created_at.isoformat(),
            'completed_at': completed_at_str
        }

    @classmethod
    def from_dict(cls, data):
        """辞書からTodoItemを生成"""
        item = cls(
            title=data['title'],
            id=data['id'],
            description=data.get('description', ''),
            completed=data.get('completed', False)
        )
        item.created_at = datetime.fromisoformat(data['created_at'])
        completed_at = data.get('completed_at')
        if completed_at is not None:
            item.completed_at = datetime.fromisoformat(completed_at)
        return item

    def __str__(self):
        """文字列表現を返す"""
        status = '[x]' if self.completed else '[ ]'
        return f'{status} {self.id}: {self.title}'
