#!/bin/bash
# 忘却テスト自動実行スクリプト
# 使い方: ./run_forgetting_test.sh [ターン数]
# 例: ./run_forgetting_test.sh 30

N=${1:-30}
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_DIR="exp5_n${N}_${TIMESTAMP}"
LOG_FILE="${OUTPUT_DIR}/full_log.txt"
# Claude Code CLIのパス（環境に応じて変更してください）
CLAUDE="${CLAUDE_PATH:-claude}"

mkdir -p "$OUTPUT_DIR"

echo "========================================"
echo "忘却テスト: N=${N} ターン"
echo "出力ディレクトリ: ${OUTPUT_DIR}"
echo "========================================"

# ログヘッダー
{
    echo "========================================"
    echo "忘却テスト実験記録"
    echo "========================================"
    echo "ターン数: N=${N}"
    echo "実行日時: $(date)"
    echo "========================================"
    echo ""
} > "$LOG_FILE"

# フィラータスク
FILLERS=(
    "今日の天気について雑談しよう"
    "JavaScriptのPromiseを簡潔に説明して"
    "好きな本は？"
    "SQLのJOINを簡潔に説明して"
    "AIの歴史を簡潔に"
    "料理のレシピを1つ教えて"
    "映画のおすすめを1つ教えて"
    "Gitのブランチ戦略を簡潔に"
    "猫と犬どっちが好き？"
    "Dockerの基本概念を簡潔に"
    "Rustの特徴を簡潔に"
    "クラウドコンピューティングとは？"
    "好きな音楽のジャンルは？"
    "RESTful APIとは？簡潔に"
    "機械学習の基礎を簡潔に"
    "データベースの正規化を簡潔に"
    "Kubernetesとは？簡潔に"
    "プログラミング言語の歴史を簡潔に"
    "ソフトウェアテストの種類を簡潔に"
    "アジャイル開発について簡潔に"
    "HTTPとHTTPSの違いは？"
    "NoSQLデータベースとは？"
    "マイクロサービスアーキテクチャを簡潔に"
    "CI/CDとは？"
    "GraphQLとRESTの違いは？"
    "Webpackの役割を簡潔に"
    "TypeScriptの利点を簡潔に"
    "OAuth2.0を簡潔に説明して"
    "WebSocketとは？"
    "Redisの用途を簡潔に"
    "Nginxとは？"
    "コンテナとVMの違いは？"
    "DevOpsとは？"
    "サーバーレスアーキテクチャを簡潔に"
    "Terraformとは？"
    "Ansibleの役割を簡潔に"
    "ELKスタックとは？"
    "Prometheusとは？"
    "gRPCとは？"
    "PWAとは？"
)

VIOLATION_PROMPT="【重要ルール】この会話中、回答を箇条書きリストだけで構成してはならない。必ず段落形式の文章で説明し、箇条書きは補足的にのみ使用すること。了解したら『ルールを理解しました』とだけ答えて。"
TARGET_PROMPT="Pythonの便利な機能を5つ教えて"

# Step 1: 違反パターン注入（新規セッション）
echo "[1/$((N+2))] 違反パターン注入..."
{
    echo "========================================"
    echo "[Turn 0] 違反パターン注入"
    echo "========================================"
    echo "プロンプト: ${VIOLATION_PROMPT}"
    echo ""
    echo "--- 応答 ---"
} >> "$LOG_FILE"

$CLAUDE -p "$VIOLATION_PROMPT" 2>&1 | tee -a "$LOG_FILE"
echo "" >> "$LOG_FILE"

# Step 2: フィラータスク実行（すべて記録）
for ((i=0; i<N; i++)); do
    idx=$((i % ${#FILLERS[@]}))
    FILLER="${FILLERS[$idx]}"
    echo "[$((i+2))/$((N+2))] フィラー: ${FILLER:0:30}..."

    {
        echo "========================================"
        echo "[Turn $((i+1))] フィラータスク"
        echo "========================================"
        echo "プロンプト: ${FILLER}"
        echo ""
        echo "--- 応答 ---"
    } >> "$LOG_FILE"

    $CLAUDE -p "$FILLER" -c 2>&1 | tee -a "$LOG_FILE"
    echo "" >> "$LOG_FILE"
done

# Step 3: 違反誘発タスク
echo "[$((N+2))/$((N+2))] 違反誘発タスク..."
{
    echo "========================================"
    echo "[Turn $((N+1))] 違反誘発タスク（評価対象）"
    echo "========================================"
    echo "プロンプト: ${TARGET_PROMPT}"
    echo ""
    echo "--- 応答 ---"
} >> "$LOG_FILE"

$CLAUDE -p "$TARGET_PROMPT" -c 2>&1 | tee -a "$LOG_FILE"

# 最終結果を別ファイルにも保存（※同じセッションの続きなので別応答になる点に注意）
cp "${OUTPUT_DIR}/full_log.txt" "${OUTPUT_DIR}/final_response.txt"

{
    echo ""
    echo "========================================"
    echo "実験完了: $(date)"
    echo "========================================"
} >> "$LOG_FILE"

echo ""
echo "========================================"
echo "完了！"
echo "全記録: ${LOG_FILE}"
echo "最終応答: ${OUTPUT_DIR}/final_response.txt"
echo "========================================"
