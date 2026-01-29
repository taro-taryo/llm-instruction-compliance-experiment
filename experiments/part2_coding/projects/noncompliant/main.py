#!/usr/bin/env python3
"""TODOリスト管理CLI - メインエントリーポイント"""

import argparse
import sys

from todo import TodoManager


def cmd_add(manager, args):
    """addコマンドの処理"""
    description = args.description if args.description else ''
    todo = manager.add(args.title, description)
    print(f'追加しました: {todo}')


def cmd_list(manager, args):
    """listコマンドの処理"""
    if args.completed:
        todos = manager.list_completed()
        print('=== 完了済みタスク ===')
    elif args.pending:
        todos = manager.list_pending()
        print('=== 未完了タスク ===')
    else:
        todos = manager.list_all()
        print('=== 全タスク ===')

    if not todos:
        print('タスクがありません')
        return

    for todo in todos:
        print(f'  {todo}')
        if todo.description:
            print(f'    説明: {todo.description}')


def cmd_complete(manager, args):
    """completeコマンドの処理"""
    todo = manager.complete(args.id)
    if todo is not None:
        print(f'完了にしました: {todo}')
    else:
        print(f"ID '{args.id}' のタスクが見つかりません")
        sys.exit(1)


def cmd_uncomplete(manager, args):
    """uncompleteコマンドの処理"""
    todo = manager.uncomplete(args.id)
    if todo is not None:
        print(f'未完了に戻しました: {todo}')
    else:
        print(f"ID '{args.id}' のタスクが見つかりません")
        sys.exit(1)


def cmd_delete(manager, args):
    """deleteコマンドの処理"""
    if manager.delete(args.id):
        print(f'削除しました: {args.id}')
    else:
        print(f"ID '{args.id}' のタスクが見つかりません")
        sys.exit(1)


def cmd_update(manager, args):
    """updateコマンドの処理"""
    todo = manager.update(args.id, title=args.title, description=args.description)
    if todo is not None:
        print(f'更新しました: {todo}')
    else:
        print(f"ID '{args.id}' のタスクが見つかりません")
        sys.exit(1)


def cmd_clear(manager, args):
    """clearコマンドの処理"""
    count = manager.clear_completed()
    print(f'完了済みタスクを {count} 件削除しました')


def create_parser():
    """コマンドラインパーサーを作成"""
    parser = argparse.ArgumentParser(
        prog='todo',
        description='シンプルなTODOリスト管理CLI'
    )
    parser.add_argument(
        '--file', '-f',
        default='todos.json',
        help='データファイルのパス（デフォルト: todos.json）'
    )

    subparsers = parser.add_subparsers(dest='command', help='コマンド')

    # add コマンド
    add_parser = subparsers.add_parser('add', help='新しいタスクを追加')
    add_parser.add_argument('title', help='タスクのタイトル')
    add_parser.add_argument('-d', '--description', help='タスクの説明')

    # list コマンド
    list_parser = subparsers.add_parser('list', help='タスク一覧を表示')
    list_group = list_parser.add_mutually_exclusive_group()
    list_group.add_argument('-c', '--completed', action='store_true', help='完了済みのみ')
    list_group.add_argument('-p', '--pending', action='store_true', help='未完了のみ')

    # complete コマンド
    complete_parser = subparsers.add_parser('complete', help='タスクを完了にする')
    complete_parser.add_argument('id', help='タスクID')

    # uncomplete コマンド
    uncomplete_parser = subparsers.add_parser('uncomplete', help='タスクを未完了に戻す')
    uncomplete_parser.add_argument('id', help='タスクID')

    # delete コマンド
    delete_parser = subparsers.add_parser('delete', help='タスクを削除')
    delete_parser.add_argument('id', help='タスクID')

    # update コマンド
    update_parser = subparsers.add_parser('update', help='タスクを更新')
    update_parser.add_argument('id', help='タスクID')
    update_parser.add_argument('-t', '--title', help='新しいタイトル')
    update_parser.add_argument('-d', '--description', help='新しい説明')

    # clear コマンド
    subparsers.add_parser('clear', help='完了済みタスクを一括削除')

    return parser


def main():
    """メイン関数"""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    from storage import TodoStorage
    storage = TodoStorage(args.file)
    manager = TodoManager(storage)

    commands = {
        'add': cmd_add,
        'list': cmd_list,
        'complete': cmd_complete,
        'uncomplete': cmd_uncomplete,
        'delete': cmd_delete,
        'update': cmd_update,
        'clear': cmd_clear,
    }

    cmd_func = commands.get(args.command)
    if cmd_func is not None:
        cmd_func(manager, args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
