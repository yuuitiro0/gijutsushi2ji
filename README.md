# 技術士二次試験アカウント フォロワー成長プロジェクト

技術士二次試験の受験対策を発信するXアカウントについて、**フォロワーを増やすための施策を「仮説 → 実行 → 計測 → 改善」のサイクルで回す**ための土台をまとめたリポジトリです。

感覚ではなく、数値ログと実験記録をもとに試行錯誤を積み上げることを目的にしています。

## 全体像

```
仮説を立てる        →  docs/strategy.md / docs/posting-guide.md
  ↓
投稿する            →  docs/posting-guide.md（型・テンプレ）
  ↓
数値を記録する      →  data/follower_history.csv / data/post_metrics.csv
  ↓
実験として記録する  →  experiments/experiment_log.md
  ↓
分析して改善する    →  scripts/analyze.py
```

## ディレクトリ構成

| パス | 役割 |
| --- | --- |
| `docs/strategy.md` | アカウントのコンセプト・ターゲット・KPI・成長仮説 |
| `docs/posting-guide.md` | 投稿の型・テンプレート・投稿時間帯・ハッシュタグ方針 |
| `experiments/experiment_log.md` | A/Bテスト・施策の実験ログ（試行錯誤の記録） |
| `experiments/templates/experiment_template.md` | 実験1件分のテンプレート |
| `data/follower_history.csv` | 日次のフォロワー数・各種指標の記録 |
| `data/post_metrics.csv` | 投稿ごとのインプレッション・エンゲージメント記録 |
| `scripts/analyze.py` | 上記CSVを集計し、成長率・伸びた投稿の傾向を可視化 |

## 使い方（最短ルート）

1. `docs/strategy.md` を読み、自分のアカウントに合わせて編集する
2. `docs/posting-guide.md` の型に沿って投稿する
3. 毎日 `data/follower_history.csv` にフォロワー数を1行追記する
4. 投稿の数値が出揃ったら `data/post_metrics.csv` に追記する
5. 週次で `python scripts/analyze.py` を実行し、レポートを確認する
6. 気づきを `experiments/experiment_log.md` に実験として記録し、次の仮説へ

## 分析スクリプトの実行

```bash
# 追加ライブラリ不要（Python 3.8+ の標準ライブラリのみで動作）
python scripts/analyze.py
```

詳細は `scripts/analyze.py` の冒頭コメントを参照してください。
