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

    print("\n✅ LangSmith UIで確認してください:")
    print("   https://smith.langchain.com/")

if __name__ == "__main__":
    main()
