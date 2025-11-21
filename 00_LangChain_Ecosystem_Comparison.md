# LangChain Ecosystem: LangChain vs LangGraph vs LangSmith

## 🎯 概要：3つのツールの役割

LangChain、LangGraph、LangSmithは、LLMアプリケーション開発のための**補完的なツール群**です。競合ではなく、それぞれ異なる役割を持ちます。

```
┌─────────────────────────────────────────────────────────────┐
│                   LLMアプリケーション開発                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐             │
│  │LangChain │───▶│LangGraph │───▶│LangSmith │             │
│  │  構築    │    │ 複雑化   │    │ 監視改善 │             │
│  └──────────┘    └──────────┘    └──────────┘             │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 比較表

| 特徴 | LangChain | LangGraph | LangSmith |
|------|-----------|-----------|-----------|
| **役割** | ビルダー（構築） | オーケストレーター（調整） | オブザーバー（監視） |
| **用途** | LLMアプリの基盤構築 | 複雑なワークフロー管理 | デバッグ・評価・監視 |
| **ワークフロー** | 線形・シンプル | グラフ・ステートフル・複雑 | フレームワーク非依存 |
| **ステート管理** | 基本的 | 高度（永続化・ループ） | N/A（監視のみ） |
| **主要機能** | プロンプト、ツール、メモリ、RAG | ノード、エッジ、条件分岐、リトライ | トレーシング、評価、モニタリング |
| **対象ユーザー** | LLM初心者〜中級者 | 上級者・エージェント開発者 | 全開発者（運用・品質担保） |
| **依存関係** | 独立 | LangChain上に構築 | 独立（任意のフレームワーク対応） |

---

## 1️⃣ LangChain: The Foundation（基盤）

### 🔹 何のためのツールか
**LLMアプリケーションを構築するためのモジュラーフレームワーク**

### 🔹 主な特徴
- **シンプルで線形なワークフロー**向け
- プロンプト、ツール、メモリ、リトリーバーの再利用可能なコンポーネント
- LCEL（LangChain Expression Language）による宣言的なチェーン定義
- RAG（Retrieval-Augmented Generation）パイプライン構築が容易

### 🔹 ユースケース
- ✅ シンプルなチャットボット
- ✅ ドキュメントQ&A
- ✅ RAGパイプライン
- ✅ 要約・翻訳などの単一タスク
- ❌ 複雑なエージェント（LangGraphが適切）

### 🔹 コード例（概念）
```python
from langchain.prompts import ChatPromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain.schema.output_parser import StrOutputParser

# シンプルな線形チェーン
chain = (
    ChatPromptTemplate.from_template("Tell me a joke about {topic}")
    | ChatOpenAI()
    | StrOutputParser()
)

result = chain.invoke({"topic": "cats"})
```

---

## 2️⃣ LangGraph: The Orchestrator（オーケストレーター）

### 🔹 何のためのツールか
**複雑でステートフルな、グラフベースのワークフローを管理するフレームワーク**

### 🔹 主な特徴
- **グラフ構造**でワークフローを表現（DAGではなくサイクルも可）
- **ステート管理**：ノード間で状態を永続化
- **条件分岐**：LLMの出力に応じて動的にパスを選択
- **ループ・リトライ**：失敗時の再試行や反復処理
- **マルチエージェント**：複数のエージェントが協調動作

### 🔹 ユースケース
- ✅ 自律型AIエージェント
- ✅ マルチステップの意思決定システム
- ✅ ヒューマン・イン・ザ・ループ（承認フロー）
- ✅ エラーリトライが必要な本番システム
- ❌ シンプルなQ&A（オーバーキル）

### 🔹 コード例（概念）
```python
from langgraph.graph import StateGraph

# グラフ定義
workflow = StateGraph()

# ノードを追加
workflow.add_node("analyze", analyze_node)
workflow.add_node("decide", decide_node)
workflow.add_node("act", act_node)

# 条件分岐を含むエッジ
workflow.add_conditional_edges(
    "decide",
    should_continue,
    {
        "continue": "act",
        "end": END
    }
)

app = workflow.compile()
```

---

## 3️⃣ LangSmith: The Observer（監視者）

### 🔹 何のためのツールか
**LLMアプリケーションの監視、デバッグ、評価のためのプラットフォーム**

### 🔹 主な特徴
- **フレームワーク非依存**：LangChain/LangGraph以外でも使用可能
- **トレーシング**：各ステップの入出力を可視化
- **評価**：プロンプトのバリエーションやデータセットでのベンチマーク
- **モニタリング**：コスト、レイテンシ、品質をダッシュボードで追跡
- **アラート**：異常検知時に通知

### 🔹 ユースケース
- ✅ 本番環境のパフォーマンス追跡
- ✅ プロンプトのA/Bテスト
- ✅ リグレッションテスト（品質劣化の検出）
- ✅ デバッグ（どのステップで失敗したか特定）
- ✅ コスト最適化

### 🔹 セットアップ例
```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your-api-key"

# これだけでトレーシングが有効化される！
# LangChain/LangGraphのコードは変更不要
```

---

## 🔗 3つのツールの連携

### フルスタック開発フロー

```
1. [LangChain] シンプルなRAGチャットボットを構築
              ↓
2. [LangSmith] トレーシングで問題箇所を特定
              ↓
3. [LangGraph] 複雑なエージェントに拡張（条件分岐・リトライ追加）
              ↓
4. [LangSmith] 本番環境で継続的に監視・評価
```

### 実務での使い分け

| フェーズ | 使うツール | 目的 |
|----------|-----------|------|
| **PoC・プロトタイプ** | LangChain | 素早く動くものを作る |
| **複雑化・エージェント化** | LangGraph | 制御フローを高度化 |
| **デバッグ・最適化** | LangSmith | 問題特定・品質改善 |
| **本番運用** | LangSmith | 監視・アラート・コスト管理 |

---

## 🎓 学習の推奨順序

### 初心者
1. **LangChain** → 基礎を学ぶ（プロンプト、チェーン、RAG）
2. **LangSmith** → トレーシングで理解を深める
3. **LangGraph** → 複雑なユースケースに挑戦

### 中級者
1. **LangChain** → LCEL、エージェント、ツールを習得
2. **LangGraph** → ステートフルワークフローを設計
3. **LangSmith** → 評価・ベンチマークで品質向上

### 上級者
1. **LangGraph** → マルチエージェント、カスタムノード
2. **LangSmith** → 本番監視、カスタム評価指標
3. **LangChain** → カスタムコンポーネント開発

---

## ⚡ クイックヒント

### LangChainを選ぶべき時
- 「シンプルなQ&Aボットを作りたい」
- 「RAGパイプラインが必要」
- 「プロンプトテンプレートを再利用したい」

### LangGraphを選ぶべき時
- 「エージェントが複数のツールを自律的に使う」
- 「承認フローが必要（ヒューマン・イン・ザ・ループ）」
- 「失敗時に自動リトライさせたい」

### LangSmithを選ぶべき時
- 「なぜこの回答が生成されたか知りたい」
- 「プロンプト変更が品質に与える影響を測定したい」
- 「本番環境のコスト・レイテンシを監視したい」

---

## 📌 まとめ

| | LangChain | LangGraph | LangSmith |
|---|-----------|-----------|-----------|
| **一言で言うと** | LLMアプリの部品箱 | 複雑なワークフローエンジン | LLMアプリの顕微鏡 |
| **メタファー** | レゴブロック | 電気回路図 | デバッガ＋メトリクス |
| **開発フェーズ** | 構築 | 構築（高度） | 運用・改善 |
| **必須スキル** | Python、LLM基礎 | グラフ理論、状態管理 | データ分析、DevOps |

**最適な戦略**: 3つを組み合わせて使う！
- LangChainで素早く構築
- LangGraphで複雑化に対応
- LangSmithで品質とパフォーマンスを保証

---

## 🔗 参考リンク

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangSmith Documentation](https://docs.smith.langchain.com/)
