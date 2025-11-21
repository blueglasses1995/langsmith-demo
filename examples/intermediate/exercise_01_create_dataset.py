"""
Exercise 1: データセットの作成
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
