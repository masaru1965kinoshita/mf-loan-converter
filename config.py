"""
マネーフォワードクラウド用設定ファイル
"""

# 勘定科目マッピング
ACCOUNT_MAPPING = {
    'principal': '長期借入金',  # 元金
    'interest': '支払利息',      # 利息
    'bank': '普通預金'           # 銀行口座
}

# デフォルト値
DEFAULT_BANK_NAME = ''  # 補助科目（銀行名）
DEFAULT_LOAN_NAME = ''  # 補助科目（ローン名）

# 税区分
TAX_CATEGORY = '対象外'

# OCR設定
TESSERACT_CONFIG = {
    'lang': 'jpn',
    'config': '--psm 6'  # Assume a single uniform block of text
}

# 日付フォーマットパターン（正規表現）
DATE_PATTERNS = [
    r'(\d{4})[/年](\d{1,2})[/月](\d{1,2})日?',  # YYYY/MM/DD, YYYY年MM月DD日
    r'令和(\d+)年(\d{1,2})月(\d{1,2})日',        # 令和X年MM月DD日
    r'平成(\d+)年(\d{1,2})月(\d{1,2})日',        # 平成X年MM月DD日
]

# 金額パターン（正規表現）
AMOUNT_PATTERNS = {
    'principal': [
        r'元[金本][\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        r'返済元金[\s:：]*([¥￥])?[\s]*([\d,]+)円?',
    ],
    'interest': [
        r'利息[\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        r'支払利息[\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        r'金利[\s:：]*([¥￥])?[\s]*([\d,]+)円?',
    ],
    'total': [
        r'合計[\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        r'支払[額金][\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        r'返済[額金][\s:：]*([¥￥])?[\s]*([\d,]+)円?',
    ]
}

# デフォルト出力ファイル名
DEFAULT_OUTPUT_CSV = 'loan_payment.csv'
