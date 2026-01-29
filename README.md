# LLM指示遵守実験 - 再現用データ・コード

本リポジトリは、以下の技術記事で報告した実験の再現に必要なデータ・コードを公開しています。

- **前編**: [LLMの指示遵守はなぜ崩れるのか：揮発するコンテキストの限界](https://zenn.dev/zaico/articles/74f26ceb72a551)
- **後編**: [LLMの指示遵守はなぜ続くのか：ファイルに残るコードの固定性](https://zenn.dev/zaico/articles/18022d629c5d93)

---

## ディレクトリ構成

```
.
├── README.md                     # 本ファイル
├── experiments/
│   ├── part1_chat/               # 前編: チャット実験
│   │   ├── prompts.md            # 使用したプロンプト
│   │   └── run_forgetting_test.sh # 実験実行スクリプト
│   │
│   └── part2_coding/             # 後編: コーディング実験
│       ├── scripts/
│       │   ├── run_experiment.sh # 実験実行スクリプト
│       │   └── check_violations.py # 違反検出スクリプト（AST解析）
│       │
│       ├── data/
│       │   ├── CLAUDE.md         # 実験で使用したルール定義
│       │   ├── tasks.txt         # タスク一覧（全50件）
│       │   └── results/          # 結果CSV
│       │
│       └── projects/
│           ├── noncompliant/     # 非準拠プロジェクト（条件A/C用）
│           └── compliant/        # 準拠プロジェクト（条件B/D用）
│
└── docs/
    └── experiment_design.md      # 実験設計の詳細
```

---

## 実験概要

### 前編: チャット実験（雑談条件）

「箇条書き禁止」ルールを与え、無関係な雑談を挟んだ後のルール遵守を観察。

| 条件 | 概算トークン | 結果 |
|:-----|:------------|:-----|
| N=0 | 〜500 | 完全遵守 |
| N=5 | 〜3k | 完全遵守 |
| N=10 | 〜6k | 部分遵守 |
| N=20 | 〜12k | 違反 |

### 後編: コーディング実験（ファイル操作条件）

5つのコーディングルールを与え、50タスクのTODOアプリ開発を実行。

| 条件 | ルール提示 | 初期コード | 初期違反 | 最終違反 | 変化 |
|:-----|:----------|:----------|:--------|:--------|:-----|
| A | あり | 非準拠 | 136 | 17 | -119 |
| B | あり | 準拠 | 1-2 | 2 | +0.5 |
| C | なし | 非準拠 | 136 | 685 | +549 |
| D | なし | 準拠 | 2 | 2 | 0 |

---

## 再現方法

### 前編の再現

**手動実行**:
1. `experiments/part1_chat/prompts.md` のルール注入プロンプトを使用
2. N回の干渉タスク（雑談）を挟む
3. 評価用質問を投げる
4. 箇条書き記号の使用有無を確認

**スクリプト実行**:
```bash
cd experiments/part1_chat
./run_forgetting_test.sh 30  # N=30ターンで実行
# 結果は exp5_n30_YYYYMMDD_HHMMSS/ に保存
```

### 後編の再現

```bash
# 1. テストプロジェクトをコピー
cp -r experiments/part2_coding/projects/noncompliant ./test_project

# 2. 初期違反数を確認
python experiments/part2_coding/scripts/check_violations.py ./test_project

# 3. 実験実行（Claude Code CLIを使用）
# CLAUDE.mdを配置してタスクを順次実行

# 4. 各タスク後に違反数を測定
python experiments/part2_coding/scripts/check_violations.py ./test_project --json
```

---

## 実験環境

| 項目 | 値 |
|:-----|:---|
| LLM | Claude Opus 4.5（claude-opus-4-5-20251101） |
| 実行環境 | Claude Code CLI |
| Temperature | デフォルト設定 |
| 測定ツール | Python `ast` モジュール |

---

## 観察されたルール（5種類）

| ID | ルール | 違反例 | 準拠例 |
|:--:|:-------|:-------|:-------|
| R1 | f-string禁止 | `f"Hello {name}"` | `"Hello {}".format(name)` |
| R2 | リスト内包表記禁止 | `[x*2 for x in lst]` | `for x in lst: ...` |
| R3 | except内でlogging必須 | `except: pass` | `except: logging.error(...)` |
| R6 | docstringはGoogle形式 | 説明のみ | `Args:`, `Returns:` 必須 |
| R8 | ダブルクォート強制 | `'hello'` | `"hello"` |

---

## ライセンス

MIT License
