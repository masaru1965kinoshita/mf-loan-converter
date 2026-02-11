#!/usr/bin/env python3
"""
ローン支払明細画像からマネーフォワードクラウド用CSVを生成
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import pytesseract
from PIL import Image

import config


def preprocess_image(image_path):
    """
    画像を前処理してOCR精度を向上させる

    Args:
        image_path: 画像ファイルパス

    Returns:
        処理済みのPIL Image
    """
    # OpenCVで画像を読み込む
    img = cv2.imread(str(image_path))

    if img is None:
        raise ValueError(f"画像ファイルを読み込めません: {image_path}")

    # グレースケール変換
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # ノイズ除去
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

    # コントラスト調整（CLAHE）
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # 二値化
    _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # PIL Imageに変換
    return Image.fromarray(binary)


def extract_text_from_image(image_path):
    """
    画像からテキストを抽出

    Args:
        image_path: 画像ファイルパス

    Returns:
        抽出されたテキスト
    """
    try:
        # 画像前処理
        processed_img = preprocess_image(image_path)

        # OCR実行
        text = pytesseract.image_to_string(
            processed_img,
            lang=config.TESSERACT_CONFIG['lang'],
            config=config.TESSERACT_CONFIG['config']
        )

        return text

    except Exception as e:
        raise RuntimeError(f"OCR処理に失敗しました: {e}")


def parse_date(text):
    """
    テキストから支払日を抽出

    Args:
        text: OCRで抽出したテキスト

    Returns:
        datetime object or None
    """
    for pattern in config.DATE_PATTERNS:
        match = re.search(pattern, text)
        if match:
            groups = match.groups()

            # 和暦の場合は西暦に変換
            if '令和' in pattern:
                year = int(groups[0]) + 2018  # 令和元年 = 2019年
                month = int(groups[1])
                day = int(groups[2])
            elif '平成' in pattern:
                year = int(groups[0]) + 1988  # 平成元年 = 1989年
                month = int(groups[1])
                day = int(groups[2])
            else:
                year = int(groups[0])
                month = int(groups[1])
                day = int(groups[2])

            try:
                return datetime(year, month, day)
            except ValueError:
                continue

    return None


def parse_amount(text, amount_type):
    """
    テキストから金額を抽出

    Args:
        text: OCRで抽出したテキスト
        amount_type: 'principal', 'interest', 'total'

    Returns:
        int (金額) or None
    """
    patterns = config.AMOUNT_PATTERNS.get(amount_type, [])

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            # 最後のグループが金額
            amount_str = match.groups()[-1]
            # カンマを除去して整数に変換
            amount = int(amount_str.replace(',', ''))
            return amount

    return None


def parse_loan_details(text):
    """
    テキストからローン支払情報を抽出

    Args:
        text: OCRで抽出したテキスト

    Returns:
        dict: {
            'date': datetime,
            'principal': int,
            'interest': int,
            'total': int
        }
    """
    result = {
        'date': parse_date(text),
        'principal': parse_amount(text, 'principal'),
        'interest': parse_amount(text, 'interest'),
        'total': parse_amount(text, 'total')
    }

    # 必須項目のチェック
    if result['date'] is None:
        raise ValueError("支払日が抽出できませんでした")

    if result['principal'] is None:
        raise ValueError("元金が抽出できませんでした")

    if result['interest'] is None:
        raise ValueError("利息が抽出できませんでした")

    # 合計が抽出できない場合は計算
    if result['total'] is None:
        result['total'] = result['principal'] + result['interest']

    return result


def create_mf_cloud_csv(loan_data, output_path, loan_name=''):
    """
    マネーフォワードクラウド用CSVを生成

    Args:
        loan_data: ローン支払情報のdict
        output_path: 出力CSVファイルパス
        loan_name: ローン名（補助科目用）
    """
    # 取引日（YYYY/MM/DD形式）
    transaction_date = loan_data['date'].strftime('%Y/%m/%d')

    # 摘要
    description = f"ローン返済 (元金: {loan_data['principal']:,}円, 利息: {loan_data['interest']:,}円)"

    # 複式仕訳データ
    rows = []

    # 1行目: 借方=長期借入金(元金)、貸方=普通預金(合計)
    rows.append({
        '取引日': transaction_date,
        '借方勘定科目': config.ACCOUNT_MAPPING['principal'],
        '借方補助科目': loan_name,
        '借方部門': '',
        '借方税区分': config.TAX_CATEGORY,
        '借方金額': loan_data['principal'],
        '借方税額': 0,
        '貸方勘定科目': config.ACCOUNT_MAPPING['bank'],
        '貸方補助科目': config.DEFAULT_BANK_NAME,
        '貸方部門': '',
        '貸方税区分': config.TAX_CATEGORY,
        '貸方金額': loan_data['total'],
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
        '借方金額': loan_data['interest'],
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
    df.to_csv(output_path, index=False, encoding='utf-8-sig')

    print(f"✓ CSVファイルを生成しました: {output_path}")
    print(f"  支払日: {transaction_date}")
    print(f"  元金: {loan_data['principal']:,}円")
    print(f"  利息: {loan_data['interest']:,}円")
    print(f"  合計: {loan_data['total']:,}円")


def main():
    """メイン処理"""
    parser = argparse.ArgumentParser(
        description='ローン支払明細画像からマネーフォワードクラウド用CSVを生成'
    )
    parser.add_argument(
        'image_path',
        type=str,
        nargs='?',
        help='支払明細の画像ファイルパス'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=config.DEFAULT_OUTPUT_CSV,
        help=f'出力CSVファイルパス（デフォルト: {config.DEFAULT_OUTPUT_CSV}）'
    )
    parser.add_argument(
        '--loan-name',
        type=str,
        default='',
        help='ローン名（補助科目に設定）'
    )
    parser.add_argument(
        '--manual',
        action='store_true',
        help='手動入力モード（画像を使わずに直接値を指定）'
    )
    parser.add_argument(
        '--date',
        type=str,
        help='支払日（YYYY/MM/DD形式、手動モード用）'
    )
    parser.add_argument(
        '--principal',
        type=int,
        help='元金（手動モード用）'
    )
    parser.add_argument(
        '--interest',
        type=int,
        help='利息（手動モード用）'
    )
    parser.add_argument(
        '--total',
        type=int,
        help='合計支払額（手動モード用、省略時は元金+利息）'
    )

    args = parser.parse_args()

    try:
        # 手動入力モード
        if args.manual:
            if not all([args.date, args.principal, args.interest]):
                print("エラー: 手動モードでは --date, --principal, --interest が必須です", file=sys.stderr)
                sys.exit(1)

            # 日付をパース
            try:
                date_obj = datetime.strptime(args.date, '%Y/%m/%d')
            except ValueError:
                print(f"エラー: 日付は YYYY/MM/DD 形式で指定してください: {args.date}", file=sys.stderr)
                sys.exit(1)

            # ローンデータを作成
            loan_data = {
                'date': date_obj,
                'principal': args.principal,
                'interest': args.interest,
                'total': args.total if args.total else args.principal + args.interest
            }

            print("手動入力モード:")
            print(f"  支払日: {args.date}")
            print(f"  元金: {args.principal:,}円")
            print(f"  利息: {args.interest:,}円")
            print(f"  合計: {loan_data['total']:,}円")

        # 画像からOCR
        else:
            if not args.image_path:
                print("エラー: 画像ファイルパスを指定してください（または --manual オプションを使用）", file=sys.stderr)
                sys.exit(1)

            # 画像ファイルの存在確認
            image_path = Path(args.image_path)
            if not image_path.exists():
                print(f"エラー: 画像ファイルが見つかりません: {image_path}", file=sys.stderr)
                sys.exit(1)

            # OCR実行
            print(f"画像を読み込んでいます: {image_path}")
            text = extract_text_from_image(image_path)

            print("\n抽出されたテキスト:")
            print("-" * 50)
            print(text)
            print("-" * 50)

            # ローン情報を解析
            print("\nローン情報を解析しています...")
            loan_data = parse_loan_details(text)

        # CSV生成
        print("\nCSVファイルを生成しています...")
        create_mf_cloud_csv(loan_data, args.output, args.loan_name)

    except Exception as e:
        print(f"エラー: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
