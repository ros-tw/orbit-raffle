#!/usr/bin/env python3
"""
Taiwan Robotics Meetup Apr 2026 - 抽獎程式
有完成觀看任務的出席者才能參加抽獎
"""

import csv
import random
import os
import sys
from pathlib import Path

# ── 設定 ──────────────────────────────────────────────────────────────────────
CSV_FILE = Path(__file__).parent / "Taiwan Robotics Meetup Apr - 整合名單.csv"

PRIZES = [
    {"name": "🏆 NVIDIA Brev 100 USD Credit", "count": 2},
    {"name": "☕ Starbucks 星巴克禮券",         "count": 5},
]

ELIGIBLE_STATUS = "有完成觀看任務"

# ── 工具函式 ──────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause(msg="按 Enter 繼續..."):
    input(f"\n{msg}")

def load_eligible(csv_path: Path) -> list[dict]:
    """載入符合資格（有完成觀看任務）的與會者。"""
    eligible = []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("狀態", "").strip() == ELIGIBLE_STATUS:
                eligible.append({
                    "name":  row.get("全名", "").strip() or row.get("Luma名稱", "").strip(),
                    "org":   row.get("組織名稱", "").strip(),
                    "email": row.get("Luma Email", "").strip(),
                    "staff": row.get("工作人員", "").strip(),
                })
    return eligible

def build_prize_list(prizes: list[dict]) -> list[str]:
    """展開獎項清單（每個獎項重複 count 次）。"""
    result = []
    for p in prizes:
        result.extend([p["name"]] * p["count"])
    return result

def banner(title: str):
    line = "═" * 56
    print(f"\n{line}")
    print(f"  {title}")
    print(f"{line}\n")

def show_remaining(prize_list: list[str], pool: list[dict]):
    print(f"  剩餘獎項 ({len(prize_list)} 個)：")
    counts: dict[str, int] = {}
    for p in prize_list:
        counts[p] = counts.get(p, 0) + 1
    for prize, cnt in counts.items():
        print(f"    {prize}  × {cnt}")
    print(f"\n  剩餘抽獎資格人數：{len(pool)} 人")

# ── 主流程 ────────────────────────────────────────────────────────────────────
def main():
    clear()
    banner("Taiwan Robotics Meetup Apr 2026 — 抽獎系統")

    # 載入名單
    if not CSV_FILE.exists():
        print(f"[錯誤] 找不到名單檔案：{CSV_FILE}")
        sys.exit(1)

    all_eligible = load_eligible(CSV_FILE)
    prize_list   = build_prize_list(PRIZES)

    # 工作人員預設不參加抽獎，但可選擇加入
    staff      = [p for p in all_eligible if p["staff"]]
    non_staff  = [p for p in all_eligible if not p["staff"]]

    print(f"  符合資格人數（含工作人員）：{len(all_eligible)} 人")
    print(f"  工作人員：{len(staff)} 人  |  一般與會者：{len(non_staff)} 人")
    include_staff = input("\n  工作人員是否參加抽獎？(y/N) ").strip().lower() == "y"

    pool = list(all_eligible) if include_staff else list(non_staff)
    winners_log: list[dict] = []

    while prize_list and pool:
        clear()
        banner("Taiwan Robotics Meetup Apr 2026 — 抽獎系統")
        show_remaining(prize_list, pool)

        # 選獎項
        print("\n  目前獎項：")
        unique_prizes = list(dict.fromkeys(prize_list))  # 保持順序去重
        for i, p in enumerate(unique_prizes, 1):
            cnt = prize_list.count(p)
            print(f"    [{i}] {p}  × {cnt}")
        print(f"    [0] 結束抽獎")

        choice = input("\n  請選擇要抽的獎項編號：").strip()
        if choice == "0":
            break
        try:
            idx = int(choice) - 1
            if not (0 <= idx < len(unique_prizes)):
                raise ValueError
        except ValueError:
            input("  [!] 無效選擇，按 Enter 重試...")
            continue

        current_prize = unique_prizes[idx]

        # 抽獎迴圈（沒來 → 再抽）
        while pool:
            # 動畫感
            print("\n" + "  🎰 " * 10)
            input(f"\n  按 Enter 開始抽「{current_prize}」...")

            winner = random.choice(pool)
            clear()
            banner(f"🎉  得獎者！")
            print(f"  獎項：{current_prize}\n")
            print(f"  ✨  {winner['name']}")
            if winner["org"]:
                print(f"      {winner['org']}")
            if winner["email"]:
                print(f"      {winner['email']}")
            if winner["staff"]:
                print(f"      （工作人員：{winner['staff']}）")

            print("\n" + "─" * 56)
            action = input(
                "\n  此人是否在場領獎？\n"
                "  [y] 確認領獎（移除此獎項）\n"
                "  [n] 不在場（重新抽獎）\n"
                "  [s] 跳過此人，放回名單（換人抽）\n"
                "  請選擇 (y/n/s): "
            ).strip().lower()

            if action == "y":
                # 確認領獎
                prize_list.remove(current_prize)
                pool.remove(winner)
                winners_log.append({
                    "prize":  current_prize,
                    "winner": winner["name"],
                    "org":    winner["org"],
                    "email":  winner["email"],
                })
                print(f"\n  ✅ 已記錄：{winner['name']} 領取「{current_prize}」")
                pause()
                break
            elif action == "n":
                # 不在場，移出名單，重抽
                pool.remove(winner)
                print(f"\n  ⚠️  {winner['name']} 不在場，移出名單，重新抽獎...")
                pause("按 Enter 繼續重抽...")
                # 繼續 while loop 重抽
            elif action == "s":
                # 跳過，不移除，換人抽
                print(f"\n  ↩️  跳過 {winner['name']}，換人抽...")
                pause("按 Enter 繼續...")
                # 繼續 while loop 重抽（此人仍在 pool）
            else:
                print("  [!] 無效輸入，視為跳過...")
                pause()

        else:
            print("\n  ⚠️  抽獎名單已空，無法繼續此獎項。")
            prize_list.remove(current_prize)
            pause()

    # ── 結果摘要 ──────────────────────────────────────────────────────────────
    clear()
    banner("🎊  抽獎結束 — 得獎名單")
    if winners_log:
        for i, w in enumerate(winners_log, 1):
            print(f"  {i}. {w['prize']}")
            print(f"     得獎者：{w['winner']}  {w['org']}  {w['email']}")
            print()
    else:
        print("  （本次未產生得獎者）")

    if prize_list:
        print("  未抽出的獎項：")
        for p in prize_list:
            print(f"    - {p}")

    print("\n" + "═" * 56)
    input("  按 Enter 離開...")


if __name__ == "__main__":
    main()
