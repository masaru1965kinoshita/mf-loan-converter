#!/usr/bin/env python3
"""
画像から読み取った2025年の12ヶ月分のデータでCSVを生成
"""

import pandas as pd
from datetime import datetime
import config

# 画像から読み取った2025年（平成37年）のデータ
payments_2025 = [
    {"month": 1, "day": 15, "principal": 161337, "interest": 35841, "total": 197178},
    {"month": 2, "day": 15, "principal": 161559, "interest": 35619, "total": 197178},
    {"month": 3, "day": 15, "principal": 161781, "interest": 35397, "total": 197178},
    {"month": 4, "day": 15, "principal": 162004, "interest": 35174, "total": 197178},
    {"month": 5, "day": 15, "principal": 162226, "interest": 34952, "total": 197178},
    {"month": 6, "day": 15, "principal": 162449, "interest": 34729, "total": 197178},
    {"month": 7, "day": 15, "principal": 162673, "interest": 34505, "total": 197178},
    {"month": 8, "day": 15, "principal": 162896, "interest": 34282, "total": 197178},
    {"month": 9, "day": 15, "principal": 163120, "interest": 34058, "total": 197178},
    {"month": 10, "day": 15, "principal": 163345, "interest": 33833, "total": 197178},
    {"month": 11, "day": 15, "principal": 163569, "interest": 33609, "total": 197178},
    {"month": 12, "day": 15, "principal": 163794, "interest": 33384, "total": 197178},
]

rows = []

for payment in payments_2025:
    transaction_date = f"2025/{payment['month']:02d}/{payment['day']:02d}"
    description = f"ローン返済 (元金: {payment['principal']:,}円, 利息: {payment['interest']:,}円)"

    # 1行目: 借方=長期借入金(元金)、貸方=普通預金(合計)
    rows.append({
        '取引日': transaction_date,
        '借方勘定科目': config.ACCOUNT_MAPPING['principal'],
        '借方補助科目': '住宅ローン',
        '借方部門': '',
        '借方税区分': config.TAX_CATEGORY,
        '借方金額': payment['principal'],
        '借方税額': 0,
        '貸方勘定科目': config.ACCOUNT_MAPPING['bank'],
        '貸方補助科目': '',
        '貸方部門': '',
        '貸方税区分': config.TAX_CATEGORY,
        '貸方金額': payment['total'],
        '貸方税額': 0,
        '摘要': description
    })

    # 2行目: 借方=支払利息(利息)、貸方=(空欄)
    rows.append({
        '取引日': transaction_date,
        '借方勘定科目': config.ACCOUNT_MAPPING['interest'],
        '借方補助科目': '',
        '借方部門': '',
        '借方税区分': config.TAX_CATEGORY,
        '借方金額': payment['interest'],
        '借方税額': 0,
        '貸方勘定科目': '',
        '貸方補助科目': '',
        '貸方部門': '',
        '貸方税区分': '',
        '貸方金額': '',
        '貸方税額': '',
        '摘要': description
    })

# DataFrameに変換してCSV出力
df = pd.DataFrame(rows)
df.to_csv('loan_payment_2025_all.csv', index=False, encoding='utf-8-sig')

print("✓ 2025年の全12ヶ月分のCSVファイルを生成しました: loan_payment_2025_all.csv")
print(f"  合計: {len(payments_2025)}ヶ月分 × 2行 = {len(rows)}行の仕訳データ")
print(f"  期間: 2025/01/15 ～ 2025/12/15")
print(f"  年間元金返済額: {sum(p['principal'] for p in payments_2025):,}円")
print(f"  年間利息支払額: {sum(p['interest'] for p in payments_2025):,}円")
print(f"  年間支払総額: {sum(p['total'] for p in payments_2025):,}円")
