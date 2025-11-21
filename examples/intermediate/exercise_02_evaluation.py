"""
Exercise 2: 評価の実行
データセットを使ってLLMアプリケーションを評価
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langsmith.evaluation import evaluate, LangChainStringEvaluator

load_dotenv()

# 評価対象のQAチェーン
def qa_chain(inputs: dict) -> dict:
    """シンプルなQAチェーン"""
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
    prompt = ChatPromptTemplate.from_template(
        "以下の質問に簡潔に答えてください。\n\n質問: {question}\n\n回答:"
    )

    chain = prompt | llm
    response = chain.invoke({"question": inputs["question"]})

    return {"answer": response.content}

# カスタム評価関数: 長さチェック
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

def main():
    print("🧪 評価を開始します...\n")

    # 評価実行
    results = evaluate(
        qa_chain,
        data="qa-evaluation-dataset",
        evaluators=[
            length_evaluator,
            LangChainStringEvaluator("qa", config={"llm": "gpt-4o"})
        ],
        experiment_prefix="qa-evaluation-demo"
    )

    print("✅ 評価完了")
    print("LangSmith UIでデータセットページの 'Experiments' タブを確認してください")

if __name__ == "__main__":
    main()
