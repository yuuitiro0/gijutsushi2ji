#!/usr/bin/env python3
"""フォロワー成長と投稿パフォーマンスを集計するスクリプト。

data/follower_history.csv と data/post_metrics.csv を読み込み、
- フォロワーの増加トレンド（直近の純増・週平均）
- 投稿フォーマット別 / 時間帯別の平均パフォーマンス
- エンゲージメント率の高い投稿トップ5
をターミナルに出力する。

追加ライブラリ不要（Python 3.8+ の標準ライブラリのみ）。

使い方:
    python scripts/analyze.py

CSVの場所はリポジトリ直下の data/ を自動で見つけます。
サンプル行（example- や 初期値）は集計から自動で除外します。
"""

from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FOLLOWER_CSV = DATA_DIR / "follower_history.csv"
POST_CSV = DATA_DIR / "post_metrics.csv"


def _to_int(value: str) -> int:
    """空文字や非数値を0として扱う安全な整数変換。"""
    try:
        return int(float(str(value).strip()))
    except (ValueError, AttributeError):
        return 0


def load_followers() -> list[dict]:
    if not FOLLOWER_CSV.exists():
        return []
    rows = []
    with FOLLOWER_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                date = datetime.strptime(row["date"].strip(), "%Y-%m-%d").date()
            except (ValueError, KeyError):
                continue
            rows.append({"date": date, "followers": _to_int(row.get("followers", 0))})
    rows.sort(key=lambda r: r["date"])
    return rows


def load_posts() -> list[dict]:
    if not POST_CSV.exists():
        return []
    posts = []
    with POST_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            post_id = (row.get("post_id") or "").strip()
            # サンプル行は除外
            if not post_id or post_id.startswith("example"):
                continue
            impressions = _to_int(row.get("impressions"))
            engagements = (
                _to_int(row.get("likes"))
                + _to_int(row.get("reposts"))
                + _to_int(row.get("replies"))
                + _to_int(row.get("bookmarks"))
            )
            posted_at_raw = (row.get("posted_at") or "").strip()
            hour = None
            for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
                try:
                    hour = datetime.strptime(posted_at_raw, fmt).hour
                    break
                except ValueError:
                    continue
            posts.append(
                {
                    "post_id": post_id,
                    "format": (row.get("format") or "(未分類)").strip(),
                    "pillar": (row.get("pillar") or "(未分類)").strip(),
                    "impressions": impressions,
                    "engagements": engagements,
                    "bookmarks": _to_int(row.get("bookmarks")),
                    "eng_rate": (engagements / impressions * 100) if impressions else 0.0,
                    "hour": hour,
                    "summary": (row.get("summary") or "").strip(),
                }
            )
    return posts


def time_bucket(hour: int | None) -> str:
    if hour is None:
        return "不明"
    if 5 <= hour < 11:
        return "朝(5-11時)"
    if 11 <= hour < 15:
        return "昼(11-15時)"
    if 15 <= hour < 19:
        return "夕(15-19時)"
    if 19 <= hour < 24:
        return "夜(19-24時)"
    return "深夜(0-5時)"


def report_followers(rows: list[dict]) -> None:
    print("=" * 56)
    print("■ フォロワー成長")
    print("=" * 56)
    if len(rows) < 2:
        print("データが2日分未満です。data/follower_history.csv に毎日追記してください。\n")
        return

    first, last = rows[0], rows[-1]
    days = (last["date"] - first["date"]).days or 1
    total_growth = last["followers"] - first["followers"]
    print(f"期間          : {first['date']} 〜 {last['date']}（{days}日）")
    print(f"フォロワー    : {first['followers']} → {last['followers']}（純増 {total_growth:+d}）")
    print(f"1日あたり平均 : {total_growth / days:+.1f}")
    print(f"週換算        : {total_growth / days * 7:+.1f}/週")

    # 直近7日の純増
    recent = [r for r in rows if (last["date"] - r["date"]).days <= 7]
    if len(recent) >= 2:
        recent_growth = recent[-1]["followers"] - recent[0]["followers"]
        print(f"直近7日の純増 : {recent_growth:+d}")
    print()


def _avg_table(posts: list[dict], key: str, title: str) -> None:
    groups: dict[str, list[dict]] = defaultdict(list)
    for p in posts:
        groups[p[key]].append(p)

    print(f"● {title}")
    header = f"  {'区分':<14}{'件数':>4}{'平均imp':>10}{'平均eng率':>10}{'平均保存':>9}"
    print(header)
    print("  " + "-" * (len(header) - 2))
    # 平均エンゲージ率の高い順
    ordered = sorted(
        groups.items(),
        key=lambda kv: statistics.mean(p["eng_rate"] for p in kv[1]),
        reverse=True,
    )
    for name, items in ordered:
        avg_imp = statistics.mean(p["impressions"] for p in items)
        avg_eng = statistics.mean(p["eng_rate"] for p in items)
        avg_bm = statistics.mean(p["bookmarks"] for p in items)
        print(f"  {name:<14}{len(items):>4}{avg_imp:>10.0f}{avg_eng:>9.2f}%{avg_bm:>9.1f}")
    print()


def report_posts(posts: list[dict]) -> None:
    print("=" * 56)
    print("■ 投稿パフォーマンス")
    print("=" * 56)
    if not posts:
        print("集計対象の投稿がありません。data/post_metrics.csv に実データを追記してください。")
        print("（example- で始まるサンプル行は集計から除外されます）\n")
        return

    print(f"対象投稿数    : {len(posts)}\n")

    _avg_table(posts, "format", "フォーマット別の平均パフォーマンス")
    _avg_table(posts, "pillar", "コンテンツの柱(pillar)別")

    # 時間帯別
    for p in posts:
        p["_bucket"] = time_bucket(p["hour"])
    _avg_table(posts, "_bucket", "投稿時間帯別")

    # エンゲージ率トップ5
    print("● エンゲージメント率トップ5の投稿")
    top = sorted(posts, key=lambda p: p["eng_rate"], reverse=True)[:5]
    for i, p in enumerate(top, 1):
        summary = p["summary"][:30] or p["post_id"]
        print(f"  {i}. [{p['eng_rate']:5.2f}%] {p['format']:<10} {summary}")
    print()


def main() -> None:
    print()
    report_followers(load_followers())
    report_posts(load_posts())
    print("ヒント: 週次でこのスクリプトを回し、伸びた条件を experiments/experiment_log.md に記録しましょう。")
    print()


if __name__ == "__main__":
    main()
