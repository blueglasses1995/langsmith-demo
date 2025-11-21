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

    print("\n✅ LangSmith UIでチェーンの階層構造を確認してください")

if __name__ == "__main__":
    main()
