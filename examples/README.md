# LangSmith サンプルコード

このディレクトリには、ハンズオン教材で使用するサンプルコードが含まれています。

## 📁 ディレクトリ構成

```
examples/
├── beginner/          # 初級編のサンプル
├── intermediate/      # 中級編のサンプル
└── advanced/          # 上級編のサンプル
```

## 🚀 実行方法

### 1. 環境セットアップ

```bash
# リポジトリのルートディレクトリで実行
cd /path/to/langsmith-demo

# 仮想環境を作成・有効化
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存パッケージをインストール
pip install -r requirements.txt
```

### 2. 環境変数の設定

ルートディレクトリに`.env`ファイルを作成：

```bash
# .env.exampleをコピー
cp .env.example .env

# .envファイルを編集してAPIキーを設定
# OPENAI_API_KEY=sk-...
# LANGCHAIN_API_KEY=ls__...
```

### 3. サンプルコードの実行

```bash
# 初級編のExercise 1を実行
python examples/beginner/exercise_01_basic_trace.py

# 中級編のExercise 1を実行
python examples/intermediate/exercise_01_create_dataset.py
```

## 📚 各レベルの説明

### 初級編 (beginner/)

- **exercise_01_basic_trace.py**: 最初のトレース
- **exercise_02_chain_trace.py**: チェーンのトレース

LangSmithの基本的なトレーシング機能を学びます。

### 中級編 (intermediate/)

- **exercise_01_create_dataset.py**: データセットの作成
- **exercise_02_evaluation.py**: 評価の実行

データセットを使った評価とプロンプト最適化を学びます。

### 上級編 (advanced/)

- **exercise_01_monitoring.py**: 本番環境モニタリング

本番運用を想定した監視とメトリクス追跡を学びます。

## 💡 Tips

- 各サンプルコードは独立して実行可能です
- 詳しい説明は各ハンズオン教材を参照してください
- エラーが発生した場合は、環境変数とAPIキーを確認してください

## 🔗 参考

- [初級編ハンズオン](../02_Hands_On_Beginner.md)
- [中級編ハンズオン](../03_Hands_On_Intermediate.md)
- [上級編ハンズオン](../04_Hands_On_Advanced.md)
