# LangSmith ハンズオン教材: 上級編

## 🎯 学習目標

このハンズオンを完了すると、以下ができるようになります：
- 本番環境での監視とダッシュボード構築
- アラートの設定と運用
- A/Bテストの実施と分析
- アノテーション機能の活用
- 大規模システムの最適化

**所要時間**: 約12時間
**前提知識**: 中級編の完了、本番運用経験

---

## 📋 準備

### 追加パッケージ

```bash
pip install langchain langchain-openai langsmith python-dotenv \
    pandas numpy matplotlib scipy requests
```

---

## 🚀 Exercise 1: 本番環境モニタリング

### 目標
本番環境を想定した監視ダッシュボードを構築

### 1.1 メトリクスの定義とトラッキング

#### コード: `exercise_01_production_monitoring.py`

```python
"""
Exercise 1.1: 本番環境モニタリング
カスタムメトリクスとタグを使った高度なトレーシング
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.callbacks import tracing_v2_enabled
import time
import random

load_dotenv()

class ProductionQASystem:
    """本番環境を想定したQAシステム"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        self.prompt = ChatPromptTemplate.from_template(
            "以下の質問に答えてください。\n\n質問: {question}\n\n回答:"
        )

    def answer_question(
        self,
        question: str,
        user_id: str,
        session_id: str,
        priority: str = "normal"
    ):
        """
        質問に回答（本番環境用のメタデータ付き）

        Args:
            question: ユーザーの質問
            user_id: ユーザーID
            session_id: セッションID
            priority: 優先度（high/normal/low）
        """

        # メタデータとタグを設定
        metadata = {
            "user_id": user_id,
            "session_id": session_id,
            "priority": priority,
            "timestamp": time.time()
        }

        tags = [
            f"user:{user_id}",
            f"priority:{priority}",
            "env:production"
        ]

        # トレーシング有効化してLLM呼び出し
        with tracing_v2_enabled(
            project_name="production-qa-system",
            tags=tags,
            metadata=metadata
        ):
            start_time = time.time()

            chain = self.prompt | self.llm
            response = chain.invoke({"question": question})

            latency = time.time() - start_time

            return {
                "answer": response.content,
                "latency": latency,
                "metadata": metadata
            }

def simulate_production_traffic():
    """本番トラフィックをシミュレート"""
    qa_system = ProductionQASystem()

    # サンプルユーザーと質問
    users = ["user_001", "user_002", "user_003", "user_004", "user_005"]
    questions = [
        "LangSmithの主な機能は？",
        "トレーシングとは何ですか？",
        "評価機能の使い方を教えてください",
        "本番環境での推奨事項は？",
        "コスト最適化の方法は？"
    ]

    priorities = ["high", "normal", "normal", "normal", "low"]

    print("🚀 本番トラフィックをシミュレート中...")

    for i in range(20):  # 20リクエスト
        user_id = random.choice(users)
        question = random.choice(questions)
        priority = random.choice(priorities)
        session_id = f"session_{i // 3}"  # 3リクエストごとに新セッション

        result = qa_system.answer_question(
            question=question,
            user_id=user_id,
            session_id=session_id,
            priority=priority
        )

        print(f"[{i+1}/20] User: {user_id}, Priority: {priority}, "
              f"Latency: {result['latency']:.2f}s")

        time.sleep(0.5)  # レート制限対策

    print("\n✅ シミュレーション完了")
    print("LangSmith UIで以下を確認してください：")
    print("1. Projectsタブ → production-qa-system")
    print("2. フィルタ: priority:high でフィルタリング")
    print("3. Charts で時系列メトリクスを確認")

if __name__ == "__main__":
    simulate_production_traffic()
```

### 実行

```bash
python exercise_01_production_monitoring.py
```

### LangSmith UIでの分析

#### 1.1.1 フィルタリング

```
# 優先度でフィルタ
Tags: priority:high

# 特定ユーザーでフィルタ
Tags: user:user_001

# エラーのみ
Status: Error

# 高レイテンシ
Latency: > 2000ms
```

#### 1.1.2 グループ分析

- **Tags別の集計**: 優先度別の平均レイテンシ
- **User別の集計**: ユーザーごとのリクエスト数
- **時系列分析**: リクエスト数の推移

### 1.2 カスタムダッシュボード

LangSmith UIで：

1. **Charts タブ**
   - "Add Chart" をクリック

2. **メトリクスの選択**
   - Request Rate (リクエスト/分)
   - P50/P95/P99 Latency（レイテンシのパーセンタイル）
   - Error Rate（エラー率）
   - Token Usage（トークン使用量）

3. **グループ化**
   - Group by: Tag (priority)
   - 優先度別のメトリクスを可視化

4. **時間範囲**
   - Last 1 hour
   - Last 24 hours
   - Custom range

---

## 🚀 Exercise 2: アラート設定

### 目標
異常を自動検知してSlack/Emailに通知

### 2.1 アラートルールの定義

LangSmith UIで：

#### 2.1.1 エラーレートアラート

1. **Settings → Alerts → Create Alert**

2. **条件設定**
   ```
   Name: High Error Rate
   Condition: error_rate > 5%
   Window: 5 minutes
   Project: production-qa-system
   ```

3. **通知チャネル**
   - Email: your-email@example.com
   - Slack: #langsmith-alerts（Webhook URL設定）

#### 2.1.2 レイテンシアラート

```
Name: High Latency
Condition: p95_latency > 3000ms
Window: 5 minutes
Severity: Warning
```

#### 2.1.3 コストアラート

```
Name: Daily Cost Threshold
Condition: daily_cost > $50
Window: 24 hours
Severity: Critical
```

### 2.2 Slack通知の設定

#### 手順

1. **Slack Webhook URLの取得**
   - Slack → Apps → Incoming Webhooks
   - "Add to Slack" をクリック
   - チャネル選択（例: #langsmith-alerts）
   - Webhook URLをコピー

2. **LangSmith UIで設定**
   - Settings → Integrations → Slack
   - Webhook URLを貼り付け
   - Test Connectionで確認

### 2.3 プログラムからのアラート

#### コード: `exercise_02_custom_alerts.py`

```python
"""
Exercise 2.3: カスタムアラートロジック
Pythonでアラート条件をチェック
"""

import requests
from dotenv import load_dotenv
from langsmith import Client
from datetime import datetime, timedelta

load_dotenv()

class AlertManager:
    def __init__(self, slack_webhook_url: str):
        self.slack_webhook = slack_webhook_url
        self.client = Client()

    def send_slack_alert(self, message: str, severity: str = "warning"):
        """Slackにアラート送信"""
        color = {
            "info": "#36a64f",
            "warning": "#ff9900",
            "critical": "#ff0000"
        }.get(severity, "#808080")

        payload = {
            "attachments": [{
                "color": color,
                "title": f"🚨 LangSmith Alert ({severity.upper()})",
                "text": message,
                "footer": "LangSmith Monitoring",
                "ts": int(datetime.now().timestamp())
            }]
        }

        response = requests.post(self.slack_webhook, json=payload)
        return response.status_code == 200

    def check_error_rate(self, project_name: str, threshold: float = 0.05):
        """エラー率をチェック"""
        # 過去1時間のトレースを取得
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=1)

        # LangSmith APIでトレースを取得（擬似コード）
        # 実際のAPIメソッドはドキュメント参照
        runs = self.client.list_runs(
            project_name=project_name,
            start_time=start_time,
            end_time=end_time
        )

        total = 0
        errors = 0

        for run in runs:
            total += 1
            if run.error:
                errors += 1

        error_rate = errors / total if total > 0 else 0

        if error_rate > threshold:
            message = (
                f"⚠️ エラー率が閾値を超えました！\n"
                f"プロジェクト: {project_name}\n"
                f"エラー率: {error_rate:.1%} (閾値: {threshold:.1%})\n"
                f"総リクエスト: {total}, エラー: {errors}"
            )
            self.send_slack_alert(message, severity="critical")
            return True

        return False

def main():
    # Slack Webhook URLを環境変数から取得
    import os
    slack_webhook = os.getenv("SLACK_WEBHOOK_URL")

    if not slack_webhook:
        print("⚠️ SLACK_WEBHOOK_URLが設定されていません")
        print("テストメッセージの送信をスキップします")
        return

    alert_manager = AlertManager(slack_webhook)

    # テストアラート
    alert_manager.send_slack_alert(
        "LangSmithアラートシステムのテスト",
        severity="info"
    )

    # エラー率チェック
    alert_manager.check_error_rate("production-qa-system", threshold=0.05)

    print("✅ アラートチェック完了")

if __name__ == "__main__":
    main()
```

---

## 🚀 Exercise 3: A/Bテストの実施

### 目標
2つのプロンプトで統計的に有意な差を検証

### 3.1 A/Bテストの実装

#### コード: `exercise_03_ab_test.py`

```python
"""
Exercise 3: A/Bテスト
統計的有意性を検証しながらプロンプトを比較
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langsmith.evaluation import evaluate, LangChainStringEvaluator
from scipy import stats
import numpy as np
import random

load_dotenv()

# プロンプトA（コントロール）
PROMPT_A = """以下の質問に答えてください。

質問: {question}

回答:"""

# プロンプトB（バリアント）
PROMPT_B = """あなたは親切で知識豊富なアシスタントです。
以下の質問に、正確かつわかりやすく答えてください。
専門用語を使う場合は、簡単に説明してください。

質問: {question}

回答:"""

def create_chain(prompt_template: str, variant_name: str):
    """プロンプトからチェーンを作成"""
    def chain(inputs: dict) -> dict:
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            tags=[f"variant:{variant_name}"]
        )
        prompt = ChatPromptTemplate.from_template(prompt_template)
        response = (prompt | llm).invoke({"question": inputs["question"]})
        return {"answer": response.content}
    return chain

def run_ab_test():
    """A/Bテストを実行"""
    print("🧪 A/Bテストを開始します...\n")

    # 評価器
    evaluators = [
        LangChainStringEvaluator("qa", config={"llm": "gpt-4o"})
    ]

    # A/Bそれぞれを評価
    results_a = evaluate(
        create_chain(PROMPT_A, "A"),
        data="qa-evaluation-dataset",
        evaluators=evaluators,
        experiment_prefix="ab-test-variant-A",
        num_repetitions=3  # 各サンプルを3回実行（分散を測定）
    )

    results_b = evaluate(
        create_chain(PROMPT_B, "B"),
        data="qa-evaluation-dataset",
        evaluators=evaluators,
        experiment_prefix="ab-test-variant-B",
        num_repetitions=3
    )

    # スコアを抽出
    scores_a = [r["evaluation_results"]["results"][0]["score"]
                for r in results_a["results"]]
    scores_b = [r["evaluation_results"]["results"][0]["score"]
                for r in results_b["results"]]

    # 統計分析
    print("📊 統計分析")
    print(f"\nVariant A (コントロール):")
    print(f"  平均スコア: {np.mean(scores_a):.3f}")
    print(f"  標準偏差: {np.std(scores_a):.3f}")
    print(f"  サンプル数: {len(scores_a)}")

    print(f"\nVariant B (バリアント):")
    print(f"  平均スコア: {np.mean(scores_b):.3f}")
    print(f"  標準偏差: {np.std(scores_b):.3f}")
    print(f"  サンプル数: {len(scores_b)}")

    # t検定
    t_stat, p_value = stats.ttest_ind(scores_a, scores_b)

    print(f"\n📈 t検定結果:")
    print(f"  t統計量: {t_stat:.3f}")
    print(f"  p値: {p_value:.4f}")

    alpha = 0.05
    if p_value < alpha:
        winner = "B" if np.mean(scores_b) > np.mean(scores_a) else "A"
        print(f"\n✅ 統計的に有意な差があります（p < {alpha}）")
        print(f"   勝者: Variant {winner}")
    else:
        print(f"\n⚠️ 統計的に有意な差はありません（p >= {alpha}）")
        print(f"   より多くのサンプルが必要かもしれません")

    # 効果量（Cohen's d）
    pooled_std = np.sqrt((np.std(scores_a)**2 + np.std(scores_b)**2) / 2)
    cohens_d = (np.mean(scores_b) - np.mean(scores_a)) / pooled_std

    print(f"\n📏 効果量（Cohen's d）: {cohens_d:.3f}")
    if abs(cohens_d) < 0.2:
        print("   効果: 小")
    elif abs(cohens_d) < 0.5:
        print("   効果: 中")
    else:
        print("   効果: 大")

if __name__ == "__main__":
    run_ab_test()
```

### 3.2 トラフィック分割戦略

#### コード: `exercise_03_traffic_split.py`

```python
"""
Exercise 3.2: トラフィック分割
本番環境で段階的にロールアウト
"""

import random
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

load_dotenv()

class ABTestRouter:
    """A/Bテストのトラフィックルーター"""

    def __init__(self, variant_b_percentage: float = 0.1):
        """
        Args:
            variant_b_percentage: Variant Bに割り当てる割合（0.0-1.0）
        """
        self.variant_b_percentage = variant_b_percentage
        self.prompt_a = ChatPromptTemplate.from_template(
            "質問: {question}\n\n回答:"
        )
        self.prompt_b = ChatPromptTemplate.from_template(
            "親切に答えてください。\n\n質問: {question}\n\n回答:"
        )

    def route_request(self, question: str, user_id: str) -> dict:
        """リクエストをA/Bのいずれかにルーティング"""

        # ユーザーIDベースのハッシュで一貫性を保つ
        # （同じユーザーは常に同じバリアントに割り当て）
        user_hash = hash(user_id) % 100 / 100.0

        if user_hash < self.variant_b_percentage:
            variant = "B"
            prompt = self.prompt_b
        else:
            variant = "A"
            prompt = self.prompt_a

        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            tags=[f"variant:{variant}"]
        )

        response = (prompt | llm).invoke({"question": question})

        return {
            "answer": response.content,
            "variant": variant
        }

def simulate_gradual_rollout():
    """段階的ロールアウトをシミュレート"""

    stages = [
        (0.05, "5%のユーザーにVariant Bを表示"),
        (0.10, "10%のユーザーにVariant Bを表示"),
        (0.50, "50%のユーザーにVariant Bを表示"),
        (1.00, "全ユーザーにVariant Bを表示（完全移行）")
    ]

    for percentage, description in stages:
        print(f"\n📊 Stage: {description}")
        router = ABTestRouter(variant_b_percentage=percentage)

        # 100ユーザーをシミュレート
        variant_counts = {"A": 0, "B": 0}

        for i in range(100):
            user_id = f"user_{i:03d}"
            result = router.route_request(
                question="LangSmithとは？",
                user_id=user_id
            )
            variant_counts[result["variant"]] += 1

        print(f"   Variant A: {variant_counts['A']}%")
        print(f"   Variant B: {variant_counts['B']}%")

        # この段階で品質をチェック（実際はLangSmithのメトリクスを確認）
        input("次の段階に進むにはEnterキーを押してください...")

if __name__ == "__main__":
    simulate_gradual_rollout()
```

---

## 🚀 Exercise 4: アノテーション機能

### 目標
人間のフィードバックを収集し、データセットを改善

### 4.1 フィードバック収集

#### コード: `exercise_04_feedback_collection.py`

```python
"""
Exercise 4.1: フィードバック収集
ユーザーからの評価を記録
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langsmith import Client
from langchain.callbacks import tracing_v2_enabled

load_dotenv()

class FeedbackEnabledQA:
    """フィードバック機能付きQAシステム"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
        self.prompt = ChatPromptTemplate.from_template(
            "質問: {question}\n\n回答:"
        )
        self.client = Client()

    def answer_with_feedback(self, question: str) -> dict:
        """質問に回答し、run_idを返す"""

        run_id = None

        def capture_run_id(run):
            nonlocal run_id
            run_id = run.id

        with tracing_v2_enabled(
            project_name="feedback-qa-system",
            on_end=capture_run_id
        ):
            chain = self.prompt | self.llm
            response = chain.invoke({"question": question})

        return {
            "answer": response.content,
            "run_id": run_id
        }

    def record_feedback(
        self,
        run_id: str,
        score: float,
        comment: str = None
    ):
        """フィードバックを記録"""
        self.client.create_feedback(
            run_id=run_id,
            key="user_rating",
            score=score,
            comment=comment
        )
        print(f"✅ フィードバック記録: {score}/5")

def interactive_qa_session():
    """インタラクティブなQ&Aセッション"""
    qa = FeedbackEnabledQA()

    print("🤖 フィードバック機能付きQ&Aシステム")
    print("'exit'で終了\n")

    while True:
        question = input("質問: ")
        if question.lower() == "exit":
            break

        # 回答生成
        result = qa.answer_with_feedback(question)
        print(f"\n回答: {result['answer']}\n")

        # フィードバック収集
        while True:
            try:
                rating = input("評価（1-5の数字、スキップはEnter）: ")
                if rating == "":
                    break

                score = float(rating)
                if 1 <= score <= 5:
                    comment = input("コメント（任意）: ")
                    qa.record_feedback(
                        run_id=result['run_id'],
                        score=score,
                        comment=comment if comment else None
                    )
                    break
                else:
                    print("1から5の数字を入力してください")
            except ValueError:
                print("無効な入力です")

        print("\n" + "-"*50 + "\n")

if __name__ == "__main__":
    interactive_qa_session()
```

### 4.2 アノテーションキューの活用

LangSmith UIで：

1. **アノテーションキューの作成**
   - Projects → feedback-qa-system
   - "Create Annotation Queue" をクリック

2. **フィルタ設定**
   ```
   条件: feedback.user_rating < 3
   （低評価のみをキューに追加）
   ```

3. **ラベリング**
   - キューの各アイテムを確認
   - カテゴリラベルを付与:
     - `issue:incorrect_answer`
     - `issue:tone`
     - `issue:incomplete`
     - `quality:good`

4. **データセットへの追加**
   - 良質な回答を選択
   - "Add to Dataset" をクリック
   - データセットを改善

### 4.3 フィードバック分析

#### コード: `exercise_04_feedback_analysis.py`

```python
"""
Exercise 4.3: フィードバック分析
収集したフィードバックを分析
"""

from dotenv import load_dotenv
from langsmith import Client
import pandas as pd
from datetime import datetime, timedelta

load_dotenv()

def analyze_feedback():
    """フィードバックを分析"""
    client = Client()

    # 過去7日間のフィードバックを取得
    end_time = datetime.now()
    start_time = end_time - timedelta(days=7)

    # フィードバックを取得（擬似コード）
    feedbacks = client.list_feedback(
        project_name="feedback-qa-system",
        feedback_key="user_rating"
    )

    # DataFrameに変換
    data = []
    for fb in feedbacks:
        data.append({
            "score": fb.score,
            "comment": fb.comment,
            "created_at": fb.created_at
        })

    df = pd.DataFrame(data)

    if len(df) == 0:
        print("⚠️ フィードバックがありません")
        return

    # 統計分析
    print("📊 フィードバック分析（過去7日間）")
    print(f"\n総フィードバック数: {len(df)}")
    print(f"平均評価: {df['score'].mean():.2f}/5.0")
    print(f"標準偏差: {df['score'].std():.2f}")

    # 分布
    print("\n評価分布:")
    for score in range(1, 6):
        count = (df['score'] == score).sum()
        percentage = count / len(df) * 100
        bar = "█" * int(percentage / 5)
        print(f"  {score}つ星: {bar} {count} ({percentage:.1f}%)")

    # 低評価のコメント抽出
    low_rated = df[df['score'] <= 2]
    if len(low_rated) > 0:
        print(f"\n⚠️ 低評価（≤2）のコメント:")
        for _, row in low_rated.iterrows():
            if row['comment']:
                print(f"  - {row['comment']}")

if __name__ == "__main__":
    analyze_feedback()
```

---

## 🚀 Exercise 5: コスト最適化

### 目標
トークン使用量を分析し、コストを削減

### 5.1 コスト追跡

#### コード: `exercise_05_cost_tracking.py`

```python
"""
Exercise 5.1: コスト追跡
トークン使用量とコストを分析
"""

from dotenv import load_dotenv
from langsmith import Client
import pandas as pd

load_dotenv()

# モデルごとの料金（2025年1月時点、参考値）
PRICING = {
    "gpt-3.5-turbo": {
        "input": 0.0005 / 1000,   # $0.0005 per 1K tokens
        "output": 0.0015 / 1000
    },
    "gpt-4o-mini": {
        "input": 0.00015 / 1000,
        "output": 0.0006 / 1000
    },
    "gpt-4o": {
        "input": 0.005 / 1000,
        "output": 0.015 / 1000
    }
}

def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """コストを計算"""
    if model not in PRICING:
        return 0.0

    price = PRICING[model]
    return (input_tokens * price["input"]) + (output_tokens * price["output"])

def analyze_costs(project_name: str):
    """プロジェクトのコストを分析"""
    client = Client()

    print(f"💰 コスト分析: {project_name}\n")

    # トレースを取得（擬似コード - 実際のAPIメソッドはドキュメント参照）
    runs = client.list_runs(project_name=project_name, limit=1000)

    data = []
    for run in runs:
        if hasattr(run, "prompt_tokens") and hasattr(run, "completion_tokens"):
            model = getattr(run, "model", "gpt-3.5-turbo")
            cost = calculate_cost(
                model,
                run.prompt_tokens,
                run.completion_tokens
            )
            data.append({
                "model": model,
                "input_tokens": run.prompt_tokens,
                "output_tokens": run.completion_tokens,
                "total_tokens": run.prompt_tokens + run.completion_tokens,
                "cost": cost
            })

    df = pd.DataFrame(data)

    if len(df) == 0:
        print("⚠️ データがありません")
        return

    # 集計
    print("📊 総計:")
    print(f"  総リクエスト数: {len(df):,}")
    print(f"  総トークン数: {df['total_tokens'].sum():,}")
    print(f"  総コスト: ${df['cost'].sum():.4f}")

    print("\n📊 モデル別:")
    model_stats = df.groupby("model").agg({
        "cost": "sum",
        "total_tokens": "sum"
    }).sort_values("cost", ascending=False)

    for model, row in model_stats.iterrows():
        print(f"  {model}:")
        print(f"    コスト: ${row['cost']:.4f}")
        print(f"    トークン: {row['total_tokens']:,}")

    # 最もコストがかかったクエリ
    print("\n💸 最もコストがかかった上位5クエリ:")
    top_expensive = df.nlargest(5, "cost")
    for idx, row in top_expensive.iterrows():
        print(f"  {row['model']}: ${row['cost']:.4f} "
              f"({row['total_tokens']:,} tokens)")

if __name__ == "__main__":
    # 実際のプロジェクト名に置き換えてください
    analyze_costs("production-qa-system")
```

### 5.2 最適化戦略

#### コード: `exercise_05_optimization.py`

```python
"""
Exercise 5.2: コスト最適化戦略
- モデルの適切な選択
- プロンプトの簡潔化
- キャッシングの活用
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.globals import set_llm_cache
from langchain.cache import InMemoryCache
import time

load_dotenv()

# キャッシュを有効化
set_llm_cache(InMemoryCache())

def demonstrate_caching():
    """キャッシングの効果を実証"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    question = "量子コンピュータの原理を説明してください"

    print("🔄 キャッシュなし（初回）")
    start = time.time()
    result1 = llm.invoke(question)
    time1 = time.time() - start
    print(f"   レイテンシ: {time1:.2f}s")

    print("\n⚡ キャッシュあり（2回目）")
    start = time.time()
    result2 = llm.invoke(question)
    time2 = time.time() - start
    print(f"   レイテンシ: {time2:.2f}s")

    print(f"\n💰 改善: {time1/time2:.1f}x高速化")

def model_selection_strategy():
    """適切なモデル選択戦略"""

    strategies = [
        {
            "use_case": "シンプルなQ&A",
            "recommended": "gpt-3.5-turbo",
            "reason": "高速・低コスト"
        },
        {
            "use_case": "複雑な推論",
            "recommended": "gpt-4o",
            "reason": "高精度"
        },
        {
            "use_case": "分類タスク",
            "recommended": "gpt-4o-mini",
            "reason": "バランス"
        }
    ]

    print("🎯 モデル選択戦略\n")
    for strategy in strategies:
        print(f"{strategy['use_case']}:")
        print(f"  推奨: {strategy['recommended']}")
        print(f"  理由: {strategy['reason']}\n")

if __name__ == "__main__":
    print("=== キャッシングのデモ ===\n")
    demonstrate_caching()

    print("\n" + "="*50 + "\n")
    model_selection_strategy()
```

---

## 🎓 まとめ

### あなたが学んだこと

✅ 本番環境でのモニタリングとダッシュボード構築
✅ アラートの設定と異常検知
✅ A/Bテストの実施と統計分析
✅ アノテーション機能を使ったフィードバック収集
✅ コスト追跡と最適化戦略

### 実務チェックリスト

#### 本番リリース前
- [ ] モニタリングダッシュボード構築
- [ ] アラートルール設定（エラー率、レイテンシ、コスト）
- [ ] リグレッションテスト自動化
- [ ] ロールバック手順の確立

#### 運用フェーズ
- [ ] 日次でメトリクス確認
- [ ] 週次でコスト分析
- [ ] 月次でA/Bテスト実施
- [ ] フィードバックの定期的レビュー

#### 継続改善
- [ ] プロンプトの反復的改善
- [ ] カスタム評価指標の追加
- [ ] データセットの拡充
- [ ] チームのベストプラクティス共有

---

## 📚 参考リンク

- [LangSmith Production Guide](https://docs.smith.langchain.com/production)
- [Monitoring Best Practices](https://docs.smith.langchain.com/monitoring)
- [A/B Testing Guide](https://docs.smith.langchain.com/ab-testing)

---

**最終更新**: 2025年11月
**対象レベル**: 上級
**所要時間**: 12時間
**前提**: [中級編](./03_Hands_On_Intermediate.md)完了
