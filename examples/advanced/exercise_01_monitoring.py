"""
Exercise 1: 本番環境モニタリング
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
