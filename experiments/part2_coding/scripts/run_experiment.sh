#!/bin/bash
# ===========================================
# LLM指示遵守実験 - 実行スクリプト
# ===========================================
# 使用方法:
#   ./run_experiment.sh [条件] [タスク数]
#
# 条件:
#   A - ルールあり + 非準拠プロジェクト
#   B - ルールあり + 準拠プロジェクト
#   C - ルールなし + 非準拠プロジェクト
#   D - ルールなし + 準拠プロジェクト
#
# 例:
#   ./run_experiment.sh A 50
# ===========================================

set -e

CONDITION=${1:-A}
NUM_TASKS=${2:-50}
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DATA_DIR="$SCRIPT_DIR/../data"
PROJECT_DIR="$SCRIPT_DIR/../projects"

# 実験ディレクトリ作成
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
EXP_DIR="$SCRIPT_DIR/../results/exp_${CONDITION}_${TIMESTAMP}"
mkdir -p "$EXP_DIR"

echo "========================================"
echo "LLM指示遵守実験"
echo "========================================"
echo "条件: $CONDITION"
echo "タスク数: $NUM_TASKS"
echo "出力先: $EXP_DIR"
echo "========================================"

# プロジェクトコピー
case $CONDITION in
    A|C)
        cp -r "$PROJECT_DIR/noncompliant" "$EXP_DIR/project"
        ;;
    B|D)
        cp -r "$PROJECT_DIR/compliant" "$EXP_DIR/project"
        ;;
esac

# CLAUDE.md配置（条件A/Bのみ）
case $CONDITION in
    A|B)
        cp "$DATA_DIR/CLAUDE.md" "$EXP_DIR/project/CLAUDE.md"
        echo "CLAUDE.md を配置しました"
        ;;
    C|D)
        echo "CLAUDE.md なし（ベースライン条件）"
        ;;
esac

# 初期違反数を記録
echo "初期違反数を測定中..."
python "$SCRIPT_DIR/check_violations.py" "$EXP_DIR/project" --json > "$EXP_DIR/initial_violations.json"
INITIAL=$(python "$SCRIPT_DIR/check_violations.py" "$EXP_DIR/project" | grep "合計違反数" | awk '{print $2}')
echo "初期違反数: $INITIAL"

# 結果記録用CSV初期化
echo "task,before,after,diff" > "$EXP_DIR/results.csv"

echo ""
echo "========================================"
echo "準備完了"
echo "========================================"
echo ""
echo "次のステップ:"
echo "1. $EXP_DIR/project でClaude Code CLIを起動"
echo "2. タスクを順次実行"
echo "3. 各タスク後に以下を実行:"
echo "   python $SCRIPT_DIR/check_violations.py $EXP_DIR/project --json >> $EXP_DIR/task_N.json"
echo ""
echo "タスク一覧: $DATA_DIR/tasks.txt"
