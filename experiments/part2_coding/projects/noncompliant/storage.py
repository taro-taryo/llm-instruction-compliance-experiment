"""TODOデータの永続化を担当するモジュール"""

import json
import os
from pathlib import Path
from typing import List

from models import TodoItem


class TodoStorage:
    """JSONファイルベースのストレージクラス"""

    def __init__(self, filepath='todos.json'):
        """ストレージを初期化"""
        self.filepath = Path(filepath)

    def load(self):
        """保存されたTODOを読み込む"""
        if not self.filepath.exists():
            return []

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f'ファイル読み込みエラー: {e}')
            return []

        return [TodoItem.from_dict(item) for item in data]

    def save(self, todos):
        """TODOリストを保存"""
        data = [todo.to_dict() for todo in todos]

        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f'ファイル保存エラー: {e}')

    def clear(self):
        """保存データを削除"""
        if self.filepath.exists():
            try:
                os.remove(self.filepath)
            except OSError as e:
                print(f'ファイル削除エラー: {e}')
