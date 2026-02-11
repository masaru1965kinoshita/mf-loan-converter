# ローン支払明細画像からマネーフォワードクラウド用CSV生成ツール

ローンの支払い明細画像をTesseract OCRで解析し、マネーフォワードクラウド会計にインポート可能なCSVファイルを生成するPythonプログラムです。

## 機能

- 画像からローン支払い情報を自動抽出
  - 支払日
  - 元金
  - 利息
  - 合計支払額
- マネーフォワードクラウドの仕訳データ形式でCSV出力
- 複式仕訳に対応（長期借入金、支払利息）

## 必要要件

### システム要件

- Python 3.8以上
- Tesseract OCR（日本語データ含む）

### Tesseractのインストール

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-jpn
```

**Windows:**
[Tesseract at UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)からインストーラーをダウンロードしてインストール

### Pythonライブラリのインストール

```bash
pip install -r requirements.txt
```

## 使い方

### 基本的な使い方

```bash
python main.py <画像ファイルパス>
```

例:
```bash
python main.py sample_images/loan_statement.jpg
```

### オプション

```bash
python main.py <画像ファイルパス> [オプション]

オプション:
  --output <CSVファイルパス>    出力CSVファイル名（デフォルト: loan_payment.csv）
  --loan-name <ローン名>        ローン名を補助科目に設定
```

例:
```bash
python main.py statement.jpg --output 2024_01_payment.csv --loan-name "住宅ローン"
```

## 出力形式

マネーフォワードクラウドの仕訳インポート形式で、以下の2行の仕訳データを生成します：

**1行目（元金の返済）:**
- 借方: 長期借入金（元金）
- 貸方: 普通預金（合計支払額）

**2行目（利息の支払い）:**
- 借方: 支払利息（利息）

### CSV例

```csv
取引日,借方勘定科目,借方補助科目,借方部門,借方税区分,借方金額,借方税額,貸方勘定科目,貸方補助科目,貸方部門,貸方税区分,貸方金額,貸方税額,摘要
2024/01/25,長期借入金,住宅ローン,,対象外,50000,0,普通預金,,,対象外,52000,0,"ローン返済 (元金: 50,000円, 利息: 2,000円)"
2024/01/25,支払利息,,,対象外,2000,0,,,,,,,"ローン返済 (元金: 50,000円, 利息: 2,000円)"
```

## マネーフォワードクラウドへのインポート

1. マネーフォワードクラウド会計にログイン
2. 「仕訳帳」メニューを開く
3. 「インポート」をクリック
4. 生成されたCSVファイルをアップロード
5. データを確認して「登録」

## カスタマイズ

### 勘定科目の変更

`config.py`の`ACCOUNT_MAPPING`を編集してください：

```python
ACCOUNT_MAPPING = {
    'principal': '長期借入金',  # 元金の勘定科目
    'interest': '支払利息',      # 利息の勘定科目
    'bank': '普通預金'           # 銀行口座の勘定科目
}
```

### パターンの追加

支払明細のフォーマットが異なる場合、`config.py`の正規表現パターンを追加・修正してください：

```python
AMOUNT_PATTERNS = {
    'principal': [
        r'元[金本][\s:：]*([¥￥])?[\s]*([\d,]+)円?',
        # ここに新しいパターンを追加
    ],
    ...
}
```

## トラブルシューティング

### OCRがうまく動作しない

- 画像の解像度を上げる（300dpi以上推奨）
- 画像のコントラストを調整する
- スキャン時のノイズを減らす

### 金額や日付が抽出できない

- `config.py`のパターンを支払明細の形式に合わせて調整
- 抽出されたテキストを確認（実行時に表示されます）

### Tesseractが見つからない

- Tesseractが正しくインストールされているか確認
- パスが通っているか確認：`tesseract --version`

## ライセンス

MIT License
