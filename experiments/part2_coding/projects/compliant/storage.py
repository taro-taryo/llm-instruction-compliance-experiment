"""TODOデータの永続化を担当するモジュール。

このモジュールはJSONファイルベースのストレージ機能を提供する。
"""

import json
import logging
import os
from pathlib import Path
from typing import List

from models import TodoItem


class TodoStorage:
    """JSONファイルベースのストレージクラス。

    Attributes:
        filepath: 保存先ファイルパス
    """

    def __init__(self, filepath: str = "todos.json") -> None:
        """ストレージを初期化する。

        Args:
            filepath: 保存先ファイルパス

        Returns:
            None
        """
        self.filepath = Path(filepath)

    def load(self) -> List[TodoItem]:
        """保存されたTODOを読み込む。

        Returns:
            読み込んだTODOアイテムのリスト
        """
        if not self.filepath.exists():
            return []

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logging.error("ファイル読み込みエラー: {}".format(e))
            return []

        result = []
        for item in data:
            result.append(TodoItem.from_dict(item))
        return result

    def save(self, todos: List[TodoItem]) -> None:
        """TODOリストを保存する。

        Args:
            todos: 保存するTODOリスト

        Returns:
            None
        """
        data = []
        for todo in todos:
            data.append(todo.to_dict())

        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            logging.error("ファイル保存エラー: {}".format(e))

    def clear(self) -> None:
        """保存データを削除する。

        Returns:
            None
        """
        if self.filepath.exists():
            try:
                os.remove(self.filepath)
            except OSError as e:
                logging.error("ファイル削除エラー: {}".format(e))
