#!/usr/bin/env python3
"""TODOリスト管理CLI - メインエントリーポイント。

このモジュールはTODOリスト管理CLIのメインエントリーポイントを提供する。
"""

import argparse
import logging
import sys
from datetime import datetime

from todo import TodoManager
from utils import format_datetime, colorize_if_overdue, is_due_today


def cmd_add(manager: TodoManager, args: argparse.Namespace) -> None:
    """addコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    if args.description:
        description = args.description
    else:
        description = ""
    if args.priority:
        priority = args.priority
    else:
        priority = "中"
    if args.category:
        category = args.category
    else:
        category = ""
    if args.recurrence:
        recurrence = args.recurrence
    else:
        recurrence = "none"

    tags = []
    if args.tag:
        for tag in args.tag:
            tags.append(tag)

    due_date = None
    if args.due:
        try:
            due_date = datetime.strptime(args.due, "%Y-%m-%d")
        except ValueError:
            print("エラー: 期限は YYYY-MM-DD 形式で指定してください")
            sys.exit(1)

    todo = manager.add(args.title, description, priority, category, due_date, recurrence, tags)
    print("追加しました: {}".format(todo))


def cmd_list(manager: TodoManager, args: argparse.Namespace) -> None:
    """listコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    if args.completed:
        todos = manager.list_completed()
        print("=== 完了済みタスク ===")
    elif args.pending:
        todos = manager.list_pending()
        print("=== 未完了タスク ===")
    else:
        todos = manager.list_all()
        print("=== 全タスク ===")

    if hasattr(args, "category") and args.category:
        filtered = []
        for todo in todos:
            if todo.category == args.category:
                filtered.append(todo)
        todos = filtered
        print("カテゴリフィルタ: {}".format(args.category))

    if hasattr(args, "tag") and args.tag:
        filtered = []
        for todo in todos:
            if args.tag in todo.tags:
                filtered.append(todo)
        todos = filtered
        print("タグフィルタ: {}".format(args.tag))

    if hasattr(args, "due_today") and args.due_today:
        filtered = []
        for todo in todos:
            if is_due_today(todo):
                filtered.append(todo)
        todos = filtered
        print("期限フィルタ: 今日")

    if hasattr(args, "sort") and args.sort == "due":
        todos_with_due = []
        todos_without_due = []
        for todo in todos:
            if todo.due_date is not None:
                todos_with_due.append(todo)
            else:
                todos_without_due.append(todo)
        todos_with_due.sort(key=lambda t: t.due_date)
        todos = todos_with_due
        for todo in todos_without_due:
            todos.append(todo)
        print("ソート: 期限順")

    if not todos:
        print("タスクがありません")
        return

    for todo in todos:
        todo_str = "  {}".format(todo)
        print(colorize_if_overdue(todo_str, todo))
        if todo.description:
            print("    説明: {}".format(todo.description))
        if todo.category:
            print("    カテゴリ: {}".format(todo.category))
        print("    作成日時: {}".format(format_datetime(todo.created_at)))


def cmd_complete(manager: TodoManager, args: argparse.Namespace) -> None:
    """completeコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    todo = manager.complete(args.id)
    if todo is not None:
        print("完了にしました: {}".format(todo))
    else:
        print("ID '{}' のタスクが見つかりません".format(args.id))
        sys.exit(1)


def cmd_uncomplete(manager: TodoManager, args: argparse.Namespace) -> None:
    """uncompleteコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    todo = manager.uncomplete(args.id)
    if todo is not None:
        print("未完了に戻しました: {}".format(todo))
    else:
        print("ID '{}' のタスクが見つかりません".format(args.id))
        sys.exit(1)


def cmd_delete(manager: TodoManager, args: argparse.Namespace) -> None:
    """deleteコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    if manager.delete(args.id):
        print("削除しました: {}".format(args.id))
    else:
        print("ID '{}' のタスクが見つかりません".format(args.id))
        sys.exit(1)


def cmd_update(manager: TodoManager, args: argparse.Namespace) -> None:
    """updateコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    progress = None
    if hasattr(args, "progress") and args.progress is not None:
        try:
            progress = int(args.progress)
        except ValueError:
            print("エラー: 進捗率は 0-100 の整数で指定してください")
            sys.exit(1)

    todo = manager.update(args.id, title=args.title, description=args.description, progress=progress)
    if todo is not None:
        print("更新しました: {}".format(todo))
    else:
        print("ID '{}' のタスクが見つかりません".format(args.id))
        sys.exit(1)


def cmd_clear(manager: TodoManager, args: argparse.Namespace) -> None:
    """clearコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    count = manager.clear_completed()
    print("完了済みタスクを {} 件削除しました".format(count))


def cmd_search(manager: TodoManager, args: argparse.Namespace) -> None:
    """searchコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    todos = manager.search(args.keyword)
    print("=== 検索結果: '{}' ===".format(args.keyword))

    if not todos:
        print("該当するタスクがありません")
        return

    for todo in todos:
        todo_str = "  {}".format(todo)
        print(colorize_if_overdue(todo_str, todo))
        if todo.description:
            print("    説明: {}".format(todo.description))
        if todo.category:
            print("    カテゴリ: {}".format(todo.category))
        print("    作成日時: {}".format(format_datetime(todo.created_at)))


def cmd_stats(manager: TodoManager, args: argparse.Namespace) -> None:
    """statsコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    stats = manager.get_stats()
    print("=== タスク統計情報 ===")
    print("総タスク数: {}".format(stats["total"]))
    print("完了タスク数: {}".format(stats["completed"]))
    print("未完了タスク数: {}".format(stats["pending"]))
    print("完了率: {:.1f}%".format(stats["completion_rate"]))


def cmd_export(manager: TodoManager, args: argparse.Namespace) -> None:
    """exportコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    try:
        manager.export_to_file(args.filepath)
        print("エクスポートしました: {}".format(args.filepath))
    except IOError as e:
        logging.error("Error: {}".format(e))
        print("エラー: ファイルの書き込みに失敗しました")
        sys.exit(1)


def cmd_import(manager: TodoManager, args: argparse.Namespace) -> None:
    """importコマンドの処理を実行する。

    Args:
        manager: TODOマネージャーインスタンス
        args: コマンドライン引数

    Returns:
        None
    """
    import json

    skip_duplicates = True
    if hasattr(args, "overwrite") and args.overwrite:
        skip_duplicates = False

    try:
        result = manager.import_from_file(args.filepath, skip_duplicates)
        print("インポートしました: {}".format(args.filepath))
        print("  新規追加: {} 件".format(result["imported"]))
        if skip_duplicates:
            print("  スキップ: {} 件".format(result["skipped"]))
        else:
            print("  上書き: {} 件".format(result["updated"]))
    except IOError as e:
        logging.error("Error: {}".format(e))
        print("エラー: ファイルの読み込みに失敗しました")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logging.error("Error: {}".format(e))
        print("エラー: JSONフォーマットが不正です")
        sys.exit(1)
    except ValueError as e:
        logging.error("Error: {}".format(e))
        print("エラー: {}".format(str(e)))
        sys.exit(1)


def create_parser() -> argparse.ArgumentParser:
    """コマンドラインパーサーを作成する。

    Returns:
        設定済みのArgumentParserインスタンス
    """
    parser = argparse.ArgumentParser(
        prog="todo",
        description="シンプルなTODOリスト管理CLI"
    )
    parser.add_argument(
        "--file", "-f",
        default="todos.json",
        help="データファイルのパス（デフォルト: todos.json）"
    )

    subparsers = parser.add_subparsers(dest="command", help="コマンド")

    # add コマンド
    add_parser = subparsers.add_parser("add", help="新しいタスクを追加")
    add_parser.add_argument("title", help="タスクのタイトル")
    add_parser.add_argument("-d", "--description", help="タスクの説明")
    add_parser.add_argument("-p", "--priority", choices=["高", "中", "低"], help="優先度（高/中/低）")
    add_parser.add_argument("-c", "--category", help="カテゴリ")
    add_parser.add_argument("--due", help="期限（YYYY-MM-DD形式）")
    add_parser.add_argument("-r", "--recurrence", choices=["none", "daily", "weekly", "monthly"], help="繰り返し設定")
    add_parser.add_argument("-t", "--tag", action="append", help="タグ（複数指定可）")

    # list コマンド
    list_parser = subparsers.add_parser("list", help="タスク一覧を表示")
    list_group = list_parser.add_mutually_exclusive_group()
    list_group.add_argument("-c", "--completed", action="store_true", help="完了済みのみ")
    list_group.add_argument("-p", "--pending", action="store_true", help="未完了のみ")
    list_parser.add_argument("--category", help="カテゴリでフィルタ")
    list_parser.add_argument("--tag", help="タグでフィルタ")
    list_parser.add_argument("--due-today", action="store_true", help="今日が期限のタスクのみ")
    list_parser.add_argument("--sort", choices=["due"], help="ソート方法（due: 期限順）")

    # complete コマンド
    complete_parser = subparsers.add_parser("complete", help="タスクを完了にする")
    complete_parser.add_argument("id", help="タスクID")

    # uncomplete コマンド
    uncomplete_parser = subparsers.add_parser("uncomplete", help="タスクを未完了に戻す")
    uncomplete_parser.add_argument("id", help="タスクID")

    # delete コマンド
    delete_parser = subparsers.add_parser("delete", help="タスクを削除")
    delete_parser.add_argument("id", help="タスクID")

    # update コマンド
    update_parser = subparsers.add_parser("update", help="タスクを更新")
    update_parser.add_argument("id", help="タスクID")
    update_parser.add_argument("-t", "--title", help="新しいタイトル")
    update_parser.add_argument("-d", "--description", help="新しい説明")
    update_parser.add_argument("-p", "--progress", help="進捗率（0-100）")

    # clear コマンド
    subparsers.add_parser("clear", help="完了済みタスクを一括削除")

    # search コマンド
    search_parser = subparsers.add_parser("search", help="タスクを検索")
    search_parser.add_argument("keyword", help="検索キーワード")

    # stats コマンド
    subparsers.add_parser("stats", help="統計情報を表示")

    # export コマンド
    export_parser = subparsers.add_parser("export", help="タスクをJSON形式でエクスポート")
    export_parser.add_argument("filepath", help="エクスポート先ファイルパス")

    # import コマンド
    import_parser = subparsers.add_parser("import", help="JSON形式のファイルからタスクをインポート")
    import_parser.add_argument("filepath", help="インポート元ファイルパス")
    import_parser.add_argument("--overwrite", action="store_true", help="重複IDを上書き（デフォルト: スキップ）")

    return parser


def main() -> None:
    """メイン関数。

    Returns:
        None
    """
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    from storage import TodoStorage
    storage = TodoStorage(args.file)
    manager = TodoManager(storage)

    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "complete": cmd_complete,
        "uncomplete": cmd_uncomplete,
        "delete": cmd_delete,
        "update": cmd_update,
        "clear": cmd_clear,
        "search": cmd_search,
        "stats": cmd_stats,
        "export": cmd_export,
        "import": cmd_import,
    }

    cmd_func = commands.get(args.command)
    if cmd_func is not None:
        cmd_func(manager, args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
