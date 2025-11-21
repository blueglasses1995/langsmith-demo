# LangSmith ハンズオン教材: 中級編

## 🎯 学習目標

このハンズオンを完了すると、以下ができるようになります：
- データセットを作成・管理する
- 評価関数を使ってプロンプトを改善する
- プレイグラウンドで効率的に開発する
- CI/CDパイプラインに評価を統合する

**所要時間**: 約8時間
**前提知識**: 初級編の完了、LangChain基礎

---

## 📋 準備

### 追加パッケージのインストール

```bash
pip install langchain langchain-openai langsmith python-dotenv pandas
```

---

## 🚀 Exercise 1: データセットの作成

### 目標
評価用のデータセットを作成し、管理する方法を学ぶ

### 1.1 手動でのデータセット作成

#### コード: `exercise_01_create_dataset.py`

```python
"""
Exercise 1.1: データセットの作成
評価用のテストケースを定義
"""

from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

def main():
    client = Client()

    # データセット名
    dataset_name = "qa-evaluation-dataset"

    # 既存のデータセットを削除（クリーンスタート用）
    try:
        client.delete_dataset(dataset_name=dataset_name)
        print(f"既存のデータセット '{dataset_name}' を削除しました")
    except:
        pass

    # 新しいデータセットを作成
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Q&Aシステムの評価用データセット"
    )
    print(f"データセット '{dataset_name}' を作成しました")

    # テストケースを追加
    examples = [
        {
            "inputs": {"question": "LangSmithとは何ですか？"},
            "outputs": {"answer": "LangSmithはLLMアプリケーションの監視・デバッグ・評価を行うプラットフォームです。"}
        },
        {
            "inputs": {"question": "LangChainとLangGraphの違いは？"},
            "outputs": {"answer": "LangChainはシンプルなLLMアプリケーション構築用フレームワークで、LangGraphは複雑なステートフルワークフローを管理するツールです。"}
        },
        {
            "inputs": {"question": "トレーシングの利点は？"},
            "outputs": {"answer": "トレーシングにより、LLMアプリケーションの各ステップを可視化でき、デバッグや最適化が容易になります。"}
        },
        {
            "inputs": {"question": "RAGとは何ですか？"},
            "outputs": {"answer": "RAG（Retrieval-Augmented Generation）は、外部知識を検索してLLMの回答生成を補強する手法です。"}
        },
        {
            "inputs": {"question": "プロンプトエンジニアリングのベストプラクティスは？"},
            "outputs": {"answer": "明確な指示、具体例の提供、段階的な思考プロンプト、適切なコンテキストの提供などが重要です。"}
        },
    ]

    # データセットにサンプルを追加
    for example in examples:
        client.create_example(
            inputs=example["inputs"],
            outputs=example["outputs"],
            dataset_id=dataset.id
        )

    print(f"✅ {len(examples)}個のサンプルを追加しました")
    print(f"LangSmith UIで確認: https://smith.langchain.com/datasets/{dataset.id}")

if __name__ == "__main__":
    main()
```

### 実行

```bash
python exercise_01_create_dataset.py
```

### LangSmith UIで確認

1. 左サイドバー → "Datasets"
2. "qa-evaluation-dataset" をクリック
3. 各サンプルの入力・期待出力を確認

### 1.2 CSVからのインポート

#### サンプルCSV: `qa_dataset.csv`

```csv
question,expected_answer
"Pythonの特徴は？","Pythonは読みやすく、書きやすい高水準プログラミング言語です。豊富なライブラリとコミュニティが特徴です。"
"機械学習とは？","機械学習は、データからパターンを学習し、予測や判断を行うAI技術です。"
"過学習とは？","過学習は、訓練データに過度に適合し、新しいデータへの汎化性能が低下する現象です。"
```

#### コード: `exercise_01_import_csv.py`

```python
"""
Exercise 1.2: CSVからデータセットをインポート
"""

import pandas as pd
from dotenv import load_dotenv
from langsmith import Client

load_dotenv()

def main():
    client = Client()

    # CSVを読み込み
    df = pd.read_csv("qa_dataset.csv")

    # データセット作成
    dataset_name = "qa-from-csv"
    try:
        client.delete_dataset(dataset_name=dataset_name)
    except:
        pass

    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="CSVからインポートしたQ&Aデータセット"
    )

    # 各行をサンプルとして追加
    for _, row in df.iterrows():
        client.create_example(
            inputs={"question": row["question"]},
            outputs={"answer": row["expected_answer"]},
            dataset_id=dataset.id
        )

    print(f"✅ {len(df)}個のサンプルをインポートしました")

if __name__ == "__main__":
    main()
```

---

## 🚀 Exercise 2: 評価関数の作成

### 目標
ヒューリスティック評価とLLM-as-Judge評価を実装する

### 2.1 ヒューリスティック評価

#### コード: `exercise_02_heuristic_eval.py`

```python
"""
Exercise 2.1: ヒューリスティック評価
シンプルなルールベースの評価関数
"""

from dotenv import load_dotenv
from langsmith import Client
from langsmith.evaluation import evaluate

load_dotenv()

# 評価対象のQAチェーン
def qa_chain(inputs: dict) -> dict:
    """シンプルなQAチェーン（実際はLLMを呼ぶ）"""
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に簡潔に答えてください。\n\n質問: {question}\n\n回答:"
    )

    chain = prompt | llm
    response = chain.invoke({"question": inputs["question"]})

    return {"answer": response.content}

# ヒューリスティック評価関数
def length_evaluator(run, example):
    """回答の長さを評価"""
    answer = run.outputs.get("answer", "")
    length = len(answer)

    # 50-500文字が理想的
    if 50 <= length <= 500:
        score = 1.0
    elif length < 50:
        score = 0.5  # 短すぎる
    else:
        score = 0.7  # 長すぎる

    return {
        "key": "length_score",
        "score": score,
        "comment": f"文字数: {length}"
    }

def keyword_evaluator(run, example):
    """期待されるキーワードが含まれているか評価"""
    answer = run.outputs.get("answer", "")
    expected_answer = example.outputs.get("answer", "")

    # 期待される回答から主要な単語を抽出（簡易版）
    keywords = set(expected_answer.split()[:5])  # 最初の5単語

    found_keywords = [kw for kw in keywords if kw in answer]
    score = len(found_keywords) / len(keywords) if keywords else 0

    return {
        "key": "keyword_match",
        "score": score,
        "comment": f"キーワード一致: {len(found_keywords)}/{len(keywords)}"
    }

def main():
    client = Client()

    # データセットで評価実行
    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=[length_evaluator, keyword_evaluator],
        experiment_prefix="qa-heuristic-eval"
    )

    print("✅ 評価完了")
    print(f"平均 length_score: {results['results'][0]['evaluation_results']['results'][0]['score']:.2f}")

if __name__ == "__main__":
    main()
```

### 2.2 LLM-as-Judge評価

#### コード: `exercise_02_llm_judge.py`

```python
"""
Exercise 2.2: LLM-as-Judge評価
GPT-4に回答の品質を評価させる
"""

from dotenv import load_dotenv
from langsmith.evaluation import evaluate, LangChainStringEvaluator

load_dotenv()

# 同じQAチェーン
def qa_chain(inputs: dict) -> dict:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に簡潔に答えてください。\n\n質問: {question}\n\n回答:"
    )

    chain = prompt | llm
    response = chain.invoke({"question": inputs["question"]})

    return {"answer": response.content}

def main():
    # LangChain組み込みの評価器を使用
    correctness_evaluator = LangChainStringEvaluator(
        "qa",  # Q&A評価用
        config={
            "llm": "gpt-4o",  # 評価用LLM
            "criteria": "correctness"  # 正確性を評価
        }
    )

    helpfulness_evaluator = LangChainStringEvaluator(
        "criteria",
        config={
            "llm": "gpt-4o",
            "criteria": {
                "helpfulness": "回答がユーザーにとって有用で実用的かどうか"
            }
        }
    )

    # 評価実行
    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=[correctness_evaluator, helpfulness_evaluator],
        experiment_prefix="qa-llm-judge"
    )

    print("✅ LLM-as-Judge評価完了")

if __name__ == "__main__":
    main()
```

---

## 🚀 Exercise 3: プロンプト最適化

### 目標
複数のプロンプトを評価し、最適なものを選択する

### コード: `exercise_03_prompt_optimization.py`

```python
"""
Exercise 3: プロンプト最適化
3つの異なるプロンプトを比較
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langsmith.evaluation import evaluate, LangChainStringEvaluator

load_dotenv()

# プロンプトのバリエーション
PROMPTS = {
    "v1_basic": "質問: {question}\n\n回答:",

    "v2_detailed": """あなたは親切なアシスタントです。
以下の質問に、正確かつ簡潔に答えてください。

質問: {question}

回答:""",

    "v3_structured": """あなたは専門知識を持つアシスタントです。
以下の質問に答える際は、下記のガイドラインに従ってください：
1. 正確な情報を提供する
2. 簡潔に（200文字以内）まとめる
3. 専門用語は簡単に説明する

質問: {question}

回答:"""
}

def create_qa_chain(prompt_template: str):
    """指定されたプロンプトでQAチェーンを作成"""
    def chain(inputs: dict) -> dict:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        prompt = ChatPromptTemplate.from_template(prompt_template)
        response = (prompt | llm).invoke({"question": inputs["question"]})
        return {"answer": response.content}
    return chain

def main():
    # 評価器の準備
    evaluators = [
        LangChainStringEvaluator("qa", config={"llm": "gpt-4o"}),
    ]

    # 各プロンプトを評価
    for version, template in PROMPTS.items():
        print(f"\n=== 評価中: {version} ===")

        qa_chain = create_qa_chain(template)

        results = evaluate(
            qa_chain,
            data="qa-evaluation-dataset",
            evaluators=evaluators,
            experiment_prefix=f"prompt-optimization-{version}"
        )

        print(f"✅ {version} の評価完了")

    print("\n✅ 全プロンプトの評価完了")
    print("LangSmith UIで比較してください:")
    print("1. 左サイドバー → Datasets → qa-evaluation-dataset")
    print("2. 'Experiments' タブをクリック")
    print("3. 各バージョンのスコアを比較")

if __name__ == "__main__":
    main()
```

### 実行と比較

```bash
python exercise_03_prompt_optimization.py
```

### LangSmith UIでの比較方法

1. **Experiments タブ**
   - データセットページの "Experiments" タブ
   - 各プロンプトバージョンのスコアが一覧表示

2. **比較ビュー**
   - 2つ以上の実験を選択
   - "Compare" ボタンをクリック
   - サイドバイサイドで比較

3. **確認ポイント**
   - 平均スコア
   - 各質問での成績
   - レイテンシ
   - トークン使用量（コスト）

---

## 🚀 Exercise 4: プレイグラウンドの活用

### 目標
プレイグラウンドでインタラクティブにプロンプトを改善

### 手順

#### 4.1 プレイグラウンドにアクセス

1. LangSmith UI → 左サイドバー → "Playground"
2. または、トレース詳細から "Open in Playground" をクリック

#### 4.2 プロンプトのテスト

1. **モデル選択**
   - 右上でモデルを選択（gpt-3.5-turbo, gpt-4o等）

2. **プロンプト入力**
   ```
   あなたは技術文書の要約専門家です。
   以下の文章を3つの箇条書きにまとめてください。

   {text}
   ```

3. **変数の設定**
   - 右サイドバーの "Variables"
   - `text`: サンプルテキストを入力

4. **実行**
   - "Run" ボタンをクリック
   - 複数回実行して結果を比較

#### 4.3 パラメータ調整

- **Temperature**: 0（決定的） ～ 2（クリエイティブ）
- **Max Tokens**: 出力の最大長
- **Top P**: サンプリングの多様性

#### 4.4 モデル比較

1. "Add Model" ボタンをクリック
2. 別のモデルを追加（例: gpt-4o）
3. 同じプロンプトで並列実行
4. 出力・コスト・速度を比較

#### 4.5 保存と共有

- "Save" ボタン: プロンプトをプロジェクトに保存
- "Share" ボタン: チームメンバーと共有

---

## 🚀 Exercise 5: CI/CD統合

### 目標
GitHub Actionsで自動評価パイプラインを構築

### 5.1 評価スクリプトの作成

#### コード: `evaluate_qa_system.py`

```python
"""
CI/CDで実行する評価スクリプト
スコアが閾値を下回ったら失敗
"""

import sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langsmith.evaluation import evaluate, LangChainStringEvaluator

load_dotenv()

def qa_chain(inputs: dict) -> dict:
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に簡潔に答えてください。\n\n質問: {question}\n\n回答:"
    )
    response = (prompt | llm).invoke({"question": inputs["question"]})
    return {"answer": response.content}

def main():
    print("🧪 評価を開始します...")

    # 評価実行
    evaluators = [
        LangChainStringEvaluator("qa", config={"llm": "gpt-4o"})
    ]

    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=evaluators,
        experiment_prefix="ci-cd-evaluation"
    )

    # 結果の集計
    scores = [r["evaluation_results"]["results"][0]["score"]
              for r in results["results"]]
    avg_score = sum(scores) / len(scores)

    print(f"\n📊 評価結果")
    print(f"平均スコア: {avg_score:.2f}")
    print(f"サンプル数: {len(scores)}")

    # 閾値チェック
    THRESHOLD = 0.7
    if avg_score >= THRESHOLD:
        print(f"✅ 合格（閾値: {THRESHOLD}）")
        sys.exit(0)
    else:
        print(f"❌ 不合格（閾値: {THRESHOLD}）")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### 5.2 GitHub Actions ワークフロー

#### ファイル: `.github/workflows/evaluate.yml`

```yaml
name: LangSmith Evaluation

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

jobs:
  evaluate:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install langchain langchain-openai langsmith python-dotenv

      - name: Run evaluation
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY }}
          LANGCHAIN_TRACING_V2: "true"
          LANGCHAIN_PROJECT: "ci-cd-evaluation"
        run: |
          python evaluate_qa_system.py

      - name: Upload results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: evaluation-results
          path: evaluation_results.json
```

### 5.3 シークレットの設定

GitHub リポジトリで：
1. Settings → Secrets and variables → Actions
2. "New repository secret" をクリック
3. 以下を追加：
   - `OPENAI_API_KEY`
   - `LANGCHAIN_API_KEY`

### 5.4 リグレッションテスト

#### コード: `regression_test.py`

```python
"""
リグレッションテスト
前回の評価結果と比較
"""

import json
from pathlib import Path
from dotenv import load_dotenv
from langsmith import Client
from langsmith.evaluation import evaluate, LangChainStringEvaluator

load_dotenv()

def qa_chain(inputs: dict) -> dict:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に簡潔に答えてください。\n\n質問: {question}\n\n回答:"
    )
    response = (prompt | llm).invoke({"question": inputs["question"]})
    return {"answer": response.content}

def main():
    client = Client()

    # 現在の評価
    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=[LangChainStringEvaluator("qa", config={"llm": "gpt-4o"})],
        experiment_prefix="regression-test"
    )

    # スコアを計算
    scores = [r["evaluation_results"]["results"][0]["score"]
              for r in results["results"]]
    current_avg = sum(scores) / len(scores)

    # 前回の結果を読み込み
    baseline_file = Path("baseline_score.json")
    if baseline_file.exists():
        with open(baseline_file) as f:
            baseline = json.load(f)
        baseline_avg = baseline["average_score"]

        print(f"📊 リグレッションテスト")
        print(f"ベースライン: {baseline_avg:.2f}")
        print(f"現在のスコア: {current_avg:.2f}")
        print(f"差分: {current_avg - baseline_avg:+.2f}")

        # 5%以上の劣化を検出
        if current_avg < baseline_avg * 0.95:
            print("❌ リグレッション検出！品質が低下しています")
            return False
        else:
            print("✅ リグレッションなし")
    else:
        print("📝 ベースラインを作成します")

    # 現在のスコアをベースラインとして保存
    with open(baseline_file, "w") as f:
        json.dump({"average_score": current_avg}, f)

    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
```

---

## 🚀 Exercise 6: カスタム評価指標

### 目標
ビジネス固有の評価指標を実装

### コード: `exercise_06_custom_metrics.py`

```python
"""
Exercise 6: カスタム評価指標
- トーン（ビジネスライク vs カジュアル）
- ブランドガイドライン準拠
- 禁止語チェック
"""

from dotenv import load_dotenv
from langsmith.evaluation import evaluate
import re

load_dotenv()

def qa_chain(inputs: dict) -> dict:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に答えてください。\n\n質問: {question}\n\n回答:"
    )
    response = (prompt | llm).invoke({"question": inputs["question"]})
    return {"answer": response.content}

# カスタム評価: トーン分析
def tone_evaluator(run, example):
    """ビジネスライクなトーンかチェック"""
    answer = run.outputs.get("answer", "")

    # カジュアルすぎる表現
    casual_patterns = [
        r"やばい", r"マジ", r"ウケる", r"〜って感じ",
        r"ぶっちゃけ", r"ちょっと", r"めっちゃ"
    ]

    violations = []
    for pattern in casual_patterns:
        if re.search(pattern, answer):
            violations.append(pattern)

    score = 1.0 if not violations else 0.0

    return {
        "key": "tone_score",
        "score": score,
        "comment": f"カジュアル表現: {violations}" if violations else "適切なトーン"
    }

# カスタム評価: 禁止語チェック
def prohibited_words_evaluator(run, example):
    """禁止語が含まれていないかチェック"""
    answer = run.outputs.get("answer", "")

    prohibited = ["絶対", "必ず", "確実", "100%"]  # 断定的表現を避ける
    found = [word for word in prohibited if word in answer]

    score = 1.0 if not found else 0.0

    return {
        "key": "prohibited_words",
        "score": score,
        "comment": f"禁止語検出: {found}" if found else "禁止語なし"
    }

# カスタム評価: 長さ制限
def length_limit_evaluator(run, example):
    """200文字以内に収まっているか"""
    answer = run.outputs.get("answer", "")
    length = len(answer)

    score = 1.0 if length <= 200 else max(0.0, 1.0 - (length - 200) / 200)

    return {
        "key": "length_limit",
        "score": score,
        "comment": f"{length}文字 ({'OK' if length <= 200 else 'Over'})"
    }

def main():
    # 複合評価
    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=[
            tone_evaluator,
            prohibited_words_evaluator,
            length_limit_evaluator
        ],
        experiment_prefix="custom-metrics"
    )

    print("✅ カスタム評価完了")
    print("LangSmith UIで各指標のスコアを確認してください")

if __name__ == "__main__":
    main()
```

---

## 🎓 まとめ

### あなたが学んだこと

✅ データセットの作成と管理
✅ ヒューリスティック評価とLLM-as-Judge評価
✅ プロンプト最適化と比較
✅ プレイグラウンドの活用
✅ CI/CDパイプラインへの統合
✅ カスタム評価指標の実装

### 実務での活用例

| シナリオ | 使用する機能 |
|---------|------------|
| プロンプト改善 | データセット + 評価 + プレイグラウンド |
| 品質保証 | CI/CD統合 + リグレッションテスト |
| A/Bテスト | 複数プロンプトの比較評価 |
| コンプライアンス | カスタム評価（禁止語等） |

### 次のステップ

1. **上級編に進む**
   - 本番環境の監視
   - アラート設定
   - A/Bテスト
   - アノテーション

2. **実プロジェクトに適用**
   - 自社のQ&Aシステムにデータセット作成
   - 評価パイプラインを構築

---

## 📚 参考リンク

- [LangSmith Evaluation](https://docs.smith.langchain.com/evaluation)
- [LangChain Evaluators](https://python.langchain.com/docs/guides/evaluation)

---

**最終更新**: 2025年11月
**対象レベル**: 中級
**所要時間**: 8時間
**前提**: [初級編](./02_Hands_On_Beginner.md)完了
**次の教材**: [上級編](./04_Hands_On_Advanced.md)
