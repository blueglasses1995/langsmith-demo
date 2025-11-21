# LangSmith ハンズオン教材: 初級編

## 🎯 学習目標

このハンズオンを完了すると、以下ができるようになります：
- LangSmithのセットアップと基本操作
- トレーシングを使ったデバッグ
- シンプルなLLMアプリケーションの監視

**所要時間**: 約3時間
**前提知識**: Python基礎、OpenAI API基礎

---

## 📋 準備

### 必要なもの
- Python 3.9以上
- OpenAI APIキー
- LangSmith アカウント（無料プラン可）

### セットアップ

```bash
# 仮想環境の作成
python -m venv venv
source venv/bin/activate  # Windowsの場合: venv\Scripts\activate

# パッケージのインストール
pip install langchain langchain-openai langsmith python-dotenv
```

### 環境変数の設定

`.env`ファイルを作成：

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# LangSmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...
LANGCHAIN_PROJECT=langsmith-tutorial-beginner
```

**LangSmith APIキーの取得方法**:
1. https://smith.langchain.com/ にアクセス
2. 右上の Settings → API Keys
3. "Create API Key"をクリック
4. キーをコピーして`.env`に貼り付け

---

## 🔰 Exercise 1: 最初のトレース

### 目標
LangSmithでLLM呼び出しをトレースする

### コード: `exercise_01_basic_trace.py`

```python
"""
Exercise 1: 最初のトレース
LangSmithで最もシンプルなLLM呼び出しをトレースします
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage

# 環境変数の読み込み
load_dotenv()

def main():
    # LLMの初期化
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.7
    )

    # シンプルな呼び出し
    messages = [
        HumanMessage(content="日本の首都はどこですか？")
    ]

    response = llm.invoke(messages)
    print(f"回答: {response.content}")

if __name__ == "__main__":
    main()
```

### 実行

```bash
python exercise_01_basic_trace.py
```

### 確認事項

1. **LangSmith UIで確認**
   - https://smith.langchain.com/ にアクセス
   - 左サイドバーの "Projects" → "langsmith-tutorial-beginner" をクリック
   - 最新のトレースが表示されることを確認

2. **トレース詳細を確認**
   - トレースをクリック
   - 以下の情報を確認：
     - Input（入力）: "日本の首都はどこですか？"
     - Output（出力）: "東京です"（など）
     - Latency（レイテンシ）: 何ミリ秒かかったか
     - Token Usage: プロンプトトークン数、補完トークン数

### 💡 学習ポイント

- **環境変数だけで自動トレーシング**: コードを変更する必要なし
- **トレースの構造**: Input → LLM → Output
- **メタデータ**: レイテンシ、トークン数、モデル名が自動記録される

---

## 🔰 Exercise 2: チェーンのトレース

### 目標
複数ステップのチェーンをトレースし、各ステップを可視化する

### コード: `exercise_02_chain_trace.py`

```python
"""
Exercise 2: チェーンのトレース
プロンプトテンプレート → LLM → 出力パーサーのチェーンをトレース
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

load_dotenv()

def main():
    # チェーンの構築
    prompt = ChatPromptTemplate.from_messages([
        ("system", "あなたは{topic}の専門家です。簡潔に説明してください。"),
        ("human", "{question}")
    ])

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

    output_parser = StrOutputParser()

    # LCEL (LangChain Expression Language) でチェーン定義
    chain = prompt | llm | output_parser

    # 実行
    result = chain.invoke({
        "topic": "機械学習",
        "question": "過学習とは何ですか？"
    })

    print(f"回答:\n{result}")

if __name__ == "__main__":
    main()
```

### 実行して確認

```bash
python exercise_02_chain_trace.py
```

### LangSmith UIで確認すべきポイント

1. **階層構造**
   ```
   RunnableSequence (チェーン全体)
   ├── ChatPromptTemplate (プロンプト生成)
   ├── ChatOpenAI (LLM呼び出し)
   └── StrOutputParser (文字列抽出)
   ```

2. **各ステップの入出力**
   - プロンプトテンプレート: 変数が埋め込まれる様子
   - LLM: 実際に送信されたプロンプト
   - パーサー: LLMの生成結果から文字列抽出

3. **時間分析**
   - どのステップが最も時間がかかっているか
   - （ほとんどの場合、LLM呼び出しが支配的）

### 💡 学習ポイント

- **チェーンの可視化**: 各コンポーネントが別々のスパンとして記録される
- **デバッグの容易さ**: どのステップで何が起きているか一目瞭然
- **LCEL**: `|`演算子でチェーンを簡潔に定義

---

## 🔰 Exercise 3: エラーのトレース

### 目標
エラーが発生した場合のトレースを確認し、デバッグに活用する

### コード: `exercise_03_error_trace.py`

```python
"""
Exercise 3: エラーのトレース
意図的にエラーを発生させ、LangSmithでデバッグ
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

load_dotenv()

def main():
    # わざと間違ったモデル名を指定
    llm = ChatOpenAI(
        model="gpt-999-turbo",  # 存在しないモデル
        temperature=0.7
    )

    prompt = ChatPromptTemplate.from_template("Tell me about {topic}")
    chain = prompt | llm | StrOutputParser()

    try:
        result = chain.invoke({"topic": "AI"})
        print(result)
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        print("LangSmith UIでエラー詳細を確認してください")

if __name__ == "__main__":
    main()
```

### 実行

```bash
python exercise_03_error_trace.py
```

### LangSmith UIで確認

1. **エラーの視覚的表示**
   - トレース一覧で赤いエラーアイコンが表示される
   - クリックして詳細を開く

2. **エラーメッセージ**
   - どのスパンで失敗したか（ChatOpenAI）
   - エラーの種類（Model not found等）
   - スタックトレース

3. **フィルタリング**
   - 左サイドバーで "Status: Error" をフィルタ
   - エラーだけを表示

### 修正版コード: `exercise_03_fixed.py`

```python
"""
Exercise 3: 修正版
正しいモデル名に修正
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

load_dotenv()

def main():
    # 正しいモデル名
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.7
    )

    prompt = ChatPromptTemplate.from_template("Tell me about {topic}")
    chain = prompt | llm | StrOutputParser()

    result = chain.invoke({"topic": "AI"})
    print(result)

if __name__ == "__main__":
    main()
```

### 💡 学習ポイント

- **エラートラッキング**: LangSmithは自動的にエラーをキャプチャ
- **デバッグ効率化**: どのコンポーネントで失敗したか即座に分かる
- **本番環境での価値**: エラーが発生してもトレースがあれば原因特定が容易

---

## 🔰 Exercise 4: RAGアプリケーションのトレース

### 目標
実務でよくあるRAG（Retrieval-Augmented Generation）パターンをトレース

### コード: `exercise_04_rag_trace.py`

```python
"""
Exercise 4: RAGアプリケーションのトレース
ドキュメント検索 → LLM生成のフローを可視化
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain.vectorstores import FAISS
from langchain.schema import Document

load_dotenv()

def main():
    # サンプルドキュメント（実際はファイルやDBから取得）
    documents = [
        Document(
            page_content="LangSmithはLLMアプリケーションの監視・デバッグツールです。",
            metadata={"source": "doc1"}
        ),
        Document(
            page_content="LangChainはLLMアプリケーションを構築するためのフレームワークです。",
            metadata={"source": "doc2"}
        ),
        Document(
            page_content="LangGraphは複雑なステートフルワークフローを管理するツールです。",
            metadata={"source": "doc3"}
        ),
    ]

    # ベクトルストアの作成
    print("ベクトルストアを作成中...")
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.from_documents(documents, embeddings)
    retriever = vectorstore.as_retriever()

    # RAGチェーンの構築
    prompt = ChatPromptTemplate.from_template("""
以下の情報を参考に質問に答えてください。

参考情報:
{context}

質問: {question}

回答:
""")

    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

    # RAGチェーン
    def rag_chain(question: str) -> str:
        # 関連ドキュメントを検索
        docs = retriever.get_relevant_documents(question)
        context = "\n".join([doc.page_content for doc in docs])

        # LLMで生成
        chain = prompt | llm | StrOutputParser()
        return chain.invoke({
            "context": context,
            "question": question
        })

    # 実行
    question = "LangSmithとは何ですか？"
    answer = rag_chain(question)
    print(f"\n質問: {question}")
    print(f"回答: {answer}")

if __name__ == "__main__":
    main()
```

### 実行

```bash
python exercise_04_rag_trace.py
```

### LangSmith UIで確認

1. **RAGパターンの可視化**
   ```
   rag_chain
   ├── VectorStoreRetriever (ドキュメント検索)
   │   └── OpenAIEmbeddings (埋め込み生成)
   └── RunnableSequence (生成チェーン)
       ├── ChatPromptTemplate
       ├── ChatOpenAI
       └── StrOutputParser
   ```

2. **検索結果の確認**
   - Retrieverスパンをクリック
   - どのドキュメントが検索されたか確認
   - 関連度スコアを確認

3. **コンテキストの確認**
   - ChatPromptTemplateスパンをクリック
   - LLMに実際に送信されたコンテキストを確認
   - 検索されたドキュメントが正しく含まれているか検証

### 💡 学習ポイント

- **RAGの可視化**: 検索と生成の両方をトレース
- **デバッグの重要性**: 関連性の低いドキュメントが検索されていないか確認
- **実務での活用**: 本番環境で「なぜこの回答？」を追跡できる

---

## 🔰 Exercise 5: トークン使用量とコストの追跡

### 目標
トークン使用量を確認し、コスト最適化の基礎を学ぶ

### コード: `exercise_05_token_tracking.py`

```python
"""
Exercise 5: トークン使用量とコストの追跡
異なるモデルでのコスト比較
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser

load_dotenv()

def test_model(model_name: str, question: str):
    """指定されたモデルでテスト"""
    print(f"\n=== {model_name} ===")

    llm = ChatOpenAI(
        model=model_name,
        temperature=0.7,
        # モデル名をタグとして記録（LangSmithでフィルタリング可能）
        tags=[f"model:{model_name}"]
    )

    prompt = ChatPromptTemplate.from_template("{question}")
    chain = prompt | llm | StrOutputParser()

    result = chain.invoke({"question": question})
    print(f"回答: {result[:100]}...")  # 最初の100文字のみ表示

def main():
    question = """
    量子コンピュータについて、以下の点を含めて500文字程度で説明してください：
    1. 基本原理
    2. 従来のコンピュータとの違い
    3. 応用分野
    """

    # 異なるモデルで同じ質問を実行
    models = [
        "gpt-3.5-turbo",    # 安価・高速
        "gpt-4o-mini",      # 中程度
        "gpt-4o",           # 高品質・高コスト
    ]

    for model in models:
        test_model(model, question)

    print("\n✅ 完了！LangSmith UIでトークン使用量とコストを比較してください")

if __name__ == "__main__":
    main()
```

### 実行

```bash
python exercise_05_token_tracking.py
```

### LangSmith UIで確認・分析

#### 1. トークン使用量の確認

各トレースをクリックして確認：
- **Prompt Tokens**: 入力トークン数
- **Completion Tokens**: 出力トークン数
- **Total Tokens**: 合計トークン数

#### 2. モデル間の比較

| モデル | 想定プロンプトトークン | 想定補完トークン | 相対コスト |
|--------|----------------------|----------------|-----------|
| gpt-3.5-turbo | ~200 | ~300 | 1x |
| gpt-4o-mini | ~200 | ~300 | ~3x |
| gpt-4o | ~200 | ~300 | ~30x |

#### 3. フィルタリングとタグ

- 左サイドバーで "Tags" から `model:gpt-3.5-turbo` 等でフィルタ
- モデルごとの平均レイテンシやトークン使用量を比較

### 💡 学習ポイント

- **コスト意識**: トークン数 × 単価 = コスト
- **モデル選定**: ユースケースに応じて適切なモデルを選ぶ
- **タグの活用**: カスタムタグで分類・フィルタリング

---

## 🎓 まとめ

### あなたが学んだこと

✅ LangSmithの基本セットアップ
✅ トレースの確認方法
✅ チェーンの可視化
✅ エラーのデバッグ
✅ RAGアプリケーションのトレース
✅ トークン使用量とコスト追跡

### 次のステップ

1. **中級編に進む**
   - データセットの作成
   - 評価関数の使用
   - プレイグラウンドでのプロンプト最適化

2. **実際のプロジェクトに適用**
   - 自分のLLMアプリケーションにLangSmithを統合
   - トレースを見ながらデバッグ

3. **ベストプラクティスを学ぶ**
   - プロジェクトの命名規則
   - タグの付け方
   - チーム運用

---

## 📚 参考リンク

- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI API Pricing](https://openai.com/pricing)

---

## 🐛 トラブルシューティング

### トレースが表示されない

**原因1**: 環境変数が読み込まれていない

```bash
# .envファイルの内容を確認
cat .env

# 環境変数が設定されているか確認
echo $LANGCHAIN_TRACING_V2
echo $LANGCHAIN_API_KEY
```

**原因2**: プロジェクト名の不一致

- LangSmith UIで指定したプロジェクト名と`.env`の`LANGCHAIN_PROJECT`が一致しているか確認

**原因3**: ネットワークエラー

- ファイアウォール/プロキシの設定を確認
- `https://api.smith.langchain.com`にアクセスできるか確認

### エラー: "Invalid API Key"

- LangSmith APIキーが正しいか確認
- APIキーが有効期限切れでないか確認
- APIキーの権限を確認（Read/Write権限が必要）

### インポートエラー

```bash
# パッケージが正しくインストールされているか確認
pip list | grep langchain
pip list | grep langsmith

# 再インストール
pip install --upgrade langchain langchain-openai langsmith
```

---

**最終更新**: 2025年11月
**対象レベル**: 初級
**所要時間**: 3時間
**次の教材**: [中級編](./03_Hands_On_Intermediate.md)
