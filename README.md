# LangSmith 学習カリキュラム - 完全ガイド

## 📚 概要

このリポジトリは、**LangSmith**の包括的な学習カリキュラムと実務を意識したハンズオン教材を提供します。

LangSmithは、LLM（大規模言語モデル）アプリケーションの**監視・デバッグ・評価**を統合的に行うプラットフォームです。本カリキュラムを通じて、基礎から本番運用まで体系的に学ぶことができます。

---

## 🎯 対象者

- **初級者**: LLMアプリケーション開発を始めたばかりの方
- **中級者**: LangChainを使った開発経験があり、品質向上を目指す方
- **上級者**: 本番環境での運用・最適化を担当する方
- **チームリーダー**: 組織全体のLLM開発戦略を策定する方

---

## 📖 カリキュラム構成

### 📘 理論編

| ドキュメント | 内容 | 所要時間 |
|------------|------|----------|
| [00_LangChain_Ecosystem_Comparison.md](./00_LangChain_Ecosystem_Comparison.md) | LangChain, LangGraph, LangSmithの違い | 30分 |
| [01_LangSmith_Comprehensive_Curriculum.md](./01_LangSmith_Comprehensive_Curriculum.md) | 技術的原理、歴史、思想、機能一覧 | 2時間 |

### 💻 実践編（ハンズオン）

| ドキュメント | レベル | 内容 | 所要時間 |
|------------|--------|------|----------|
| [02_Hands_On_Beginner.md](./02_Hands_On_Beginner.md) | 初級 | トレーシング、デバッグ基礎 | 3時間 |
| [03_Hands_On_Intermediate.md](./03_Hands_On_Intermediate.md) | 中級 | 評価、データセット、CI/CD統合 | 8時間 |
| [04_Hands_On_Advanced.md](./04_Hands_On_Advanced.md) | 上級 | 本番監視、A/Bテスト、コスト最適化 | 12時間 |

---

## 🚀 クイックスタート

### 1. 環境セットアップ

```bash
# リポジトリをクローン
git clone <repository-url>
cd langsmith-demo

# 仮想環境を作成
python -m venv venv
source venv/bin/activate  # Windowsの場合: venv\Scripts\activate

# 依存パッケージをインストール
pip install -r requirements.txt
```

### 2. 環境変数の設定

`.env`ファイルを作成：

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# LangSmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...
LANGCHAIN_PROJECT=my-first-project
```

**LangSmith APIキーの取得**:
1. https://smith.langchain.com/ にアクセス
2. 右上の Settings → API Keys
3. "Create API Key"をクリック

### 3. 最初のトレースを実行

```bash
# 初級編のExercise 1を実行
cd examples/beginner
python exercise_01_basic_trace.py
```

LangSmith UIでトレースを確認: https://smith.langchain.com/

---

## 📚 学習パス

### 推奨学習順序

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: 全体像を理解                                         │
│ └─ 00_LangChain_Ecosystem_Comparison.md                    │
│    └─ LangSmith、LangChain、LangGraphの違いを理解          │
├─────────────────────────────────────────────────────────────┤
│ Step 2: 基礎理論を学習                                       │
│ └─ 01_LangSmith_Comprehensive_Curriculum.md                │
│    └─ 技術的原理、歴史、思想、機能一覧                       │
├─────────────────────────────────────────────────────────────┤
│ Step 3: 初級ハンズオン                                       │
│ └─ 02_Hands_On_Beginner.md                                 │
│    ├─ トレーシング基礎                                       │
│    ├─ デバッグ体験                                          │
│    └─ トークン使用量追跡                                     │
├─────────────────────────────────────────────────────────────┤
│ Step 4: 中級ハンズオン                                       │
│ └─ 03_Hands_On_Intermediate.md                             │
│    ├─ データセット作成                                       │
│    ├─ 評価関数の実装                                         │
│    ├─ プロンプト最適化                                       │
│    └─ CI/CD統合                                             │
├─────────────────────────────────────────────────────────────┤
│ Step 5: 上級ハンズオン                                       │
│ └─ 04_Hands_On_Advanced.md                                 │
│    ├─ 本番監視                                              │
│    ├─ アラート設定                                          │
│    ├─ A/Bテスト                                             │
│    └─ コスト最適化                                          │
└─────────────────────────────────────────────────────────────┘
```

### レベル別推奨期間

| レベル | 学習期間 | 目標 |
|--------|---------|------|
| 初級 | 1週間 | トレーシングでデバッグできる |
| 中級 | 2-3週間 | 評価を使ってプロンプトを改善できる |
| 上級 | 4-6週間 | 本番環境で運用・最適化できる |
| エキスパート | 継続的 | チーム全体の戦略を策定できる |

---

## 🛠️ 主要機能一覧

### 1. トレーシング（Tracing）
- LLMアプリケーションの各ステップを可視化
- 入力・出力・レイテンシ・トークン使用量を記録
- エラーの詳細なスタックトレース

### 2. 評価（Evaluation）
- データセットを使った自動評価
- ヒューリスティック評価関数
- LLM-as-Judge評価（GPT-4に評価させる）
- カスタム評価指標

### 3. モニタリング（Monitoring）
- リアルタイムダッシュボード
- コスト追跡
- レイテンシ分析
- エラーレート監視

### 4. アラート（Alerting）
- カスタムアラートルール
- Slack/Email通知
- 異常検知

### 5. プレイグラウンド（Playground）
- プロンプトのインタラクティブテスト
- モデル比較
- パラメータ調整

### 6. アノテーション（Annotation）
- 人間のフィードバック収集
- ラベリングキュー
- データセット改善

---

## 💡 実務での活用シーン

### 開発フェーズ
- **デバッグ**: トレーシングで各ステップの挙動を確認
- **プロンプト改善**: 評価を使って最適なプロンプトを選択
- **コスト見積もり**: トークン使用量から本番コストを予測

### テストフェーズ
- **リグレッションテスト**: データセットで継続的に品質チェック
- **A/Bテスト**: 複数バージョンの性能を比較
- **CI/CD統合**: GitHub Actionsで自動評価

### 本番運用フェーズ
- **監視**: ダッシュボードでメトリクスをリアルタイム追跡
- **アラート**: 異常発生時に即座に通知
- **コスト最適化**: モデル選定とプロンプト改善でコスト削減

---

## 📁 ディレクトリ構成

```
langsmith-demo/
├── README.md                                    # このファイル
├── requirements.txt                             # 依存パッケージ
├── .env.example                                 # 環境変数のテンプレート
│
├── 00_LangChain_Ecosystem_Comparison.md         # 理論編: エコシステム比較
├── 01_LangSmith_Comprehensive_Curriculum.md     # 理論編: 包括的カリキュラム
│
├── 02_Hands_On_Beginner.md                      # 実践編: 初級
├── 03_Hands_On_Intermediate.md                  # 実践編: 中級
├── 04_Hands_On_Advanced.md                      # 実践編: 上級
│
└── examples/                                    # サンプルコード
    ├── beginner/                                # 初級編のコード
    │   ├── exercise_01_basic_trace.py
    │   ├── exercise_02_chain_trace.py
    │   ├── exercise_03_error_trace.py
    │   ├── exercise_04_rag_trace.py
    │   └── exercise_05_token_tracking.py
    │
    ├── intermediate/                            # 中級編のコード
    │   ├── exercise_01_create_dataset.py
    │   ├── exercise_02_heuristic_eval.py
    │   ├── exercise_03_prompt_optimization.py
    │   └── exercise_06_custom_metrics.py
    │
    └── advanced/                                # 上級編のコード
        ├── exercise_01_production_monitoring.py
        ├── exercise_02_custom_alerts.py
        ├── exercise_03_ab_test.py
        ├── exercise_04_feedback_collection.py
        └── exercise_05_cost_tracking.py
```

---

## 🎓 学習の進め方

### 初心者向け

1. **Week 1**: 理論編を読む + 初級ハンズオン
   - LangSmithの基本概念を理解
   - トレーシングを実際に体験

2. **Week 2-3**: 中級ハンズオンの前半
   - データセットを作成
   - 評価関数を使ってみる

3. **Week 4以降**: 実際のプロジェクトに適用
   - 自分のLLMアプリにLangSmithを統合
   - トレースを見ながらデバッグ

### 中級者向け

1. **Day 1-2**: 初級ハンズオンを速習
2. **Week 1**: 中級ハンズオンを完了
3. **Week 2-3**: 上級ハンズオンの前半
4. **Week 4**: 本番環境への適用

### 上級者向け

1. **Day 1**: 初級・中級を復習
2. **Week 1**: 上級ハンズオンを完了
3. **Week 2-4**: 組織への展開計画策定
4. **Ongoing**: チームのベストプラクティス確立

---

## 🔧 トラブルシューティング

### トレースが表示されない

**原因1**: 環境変数が読み込まれていない

```bash
# 確認
echo $LANGCHAIN_TRACING_V2
echo $LANGCHAIN_API_KEY

# 再設定
source .env  # または export で個別設定
```

**原因2**: プロジェクト名の不一致

- LangSmith UIのプロジェクト名と`.env`の`LANGCHAIN_PROJECT`を確認

**原因3**: ネットワークエラー

```bash
# 接続確認
curl https://api.smith.langchain.com/info
```

### インポートエラー

```bash
# パッケージの再インストール
pip install --upgrade langchain langchain-openai langsmith
```

### APIキーエラー

- LangSmith UIでAPIキーが有効か確認
- Read/Write権限があるか確認

---

## 📚 参考リソース

### 公式ドキュメント
- [LangSmith Documentation](https://docs.smith.langchain.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

### コミュニティ
- [LangChain Discord](https://discord.gg/langchain)
- [GitHub Discussions](https://github.com/langchain-ai/langsmith-sdk/discussions)
- [YouTube: LangChain Channel](https://www.youtube.com/@LangChain)

### 認定プログラム
- [LangChain Academy](https://academy.langchain.com/)

---

## 🤝 コントリビューション

このカリキュラムへの改善提案や追加コンテンツの提案を歓迎します。

1. このリポジトリをフォーク
2. 新しいブランチを作成 (`git checkout -b feature/new-content`)
3. 変更をコミット (`git commit -am 'Add new exercise'`)
4. ブランチにプッシュ (`git push origin feature/new-content`)
5. プルリクエストを作成

---

## 📝 ライセンス

このカリキュラムはMITライセンスの下で公開されています。

---

## ✅ 学習チェックリスト

### 基礎レベル
- [ ] LangSmithとLangChain/LangGraphの違いを説明できる
- [ ] LangSmithの3つの主要機能を理解している
- [ ] トレーシングを有効化できる
- [ ] Trace Viewerで問題を特定できる

### 実践レベル
- [ ] データセットを作成・管理できる
- [ ] 3種類以上の評価関数を実装できる
- [ ] プロンプト最適化のA/B比較ができる
- [ ] CI/CDパイプラインに評価を統合できる

### 上級レベル
- [ ] 本番環境のダッシュボードを構築できる
- [ ] カスタムアラートを設定できる
- [ ] A/Bテストを設計・実施・分析できる
- [ ] コスト最適化戦略を立案できる

### エキスパートレベル
- [ ] 大規模システムのトレーシング戦略を設計できる
- [ ] チーム全体の運用ガイドラインを策定できる
- [ ] セキュリティとコンプライアンスを担保できる
- [ ] ビジネスKPIとLangSmithメトリクスを連携できる

---

## 🎯 次のステップ

このREADMEを読み終えたら：

1. **理論を学ぶ**: [00_LangChain_Ecosystem_Comparison.md](./00_LangChain_Ecosystem_Comparison.md)から開始
2. **手を動かす**: [02_Hands_On_Beginner.md](./02_Hands_On_Beginner.md)で最初のトレースを実行
3. **コミュニティに参加**: [LangChain Discord](https://discord.gg/langchain)で質問・情報交換

---

**最終更新**: 2025年11月21日
**カリキュラムバージョン**: 1.0.0
**対象LangSmithバージョン**: v0.1.x+

---

Happy Learning! 🚀
