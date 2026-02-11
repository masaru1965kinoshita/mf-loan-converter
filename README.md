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

## 画像解析の方法

このツールは2つの画像解析アプローチをサポートしています：

### 1. Claude Code による直接解析（推奨）

Claude Code (claude.ai/code) は画像を直接読み取り、表データを高精度で理解できます。特に表形式の償還予定表から複数月のデータを抽出する場合に有効です。

**使用方法：**
1. Claude Codeに画像をアップロード
2. Claudeが画像から表データを直接読み取り、値を抽出
3. 抽出したデータを基にPythonスクリプトを自動生成
4. スクリプトを実行してCSVを生成

**メリット：**
- 表形式の文書でも高精度でデータを抽出
- 複数月のデータを一括処理可能
- OCRの精度問題を回避

### 2. Tesseract OCR（自動処理）

単純なレイアウトの支払明細に対しては、Tesseract OCRによる自動抽出も利用可能です。ただし、表形式の文書では列の区別が困難で精度が低い場合があります。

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

### 1. 手動入力モード（推奨）

画像のOCRが不正確な場合や、値が既知の場合に使用：

```bash
python main.py --manual \
  --date YYYY/MM/DD \
  --principal <元金> \
  --interest <利息> \
  --loan-name "ローン名" \
  --output output.csv
```

例:
```bash
python main.py --manual --date 2025/11/15 --principal 180000 --interest 15000 --loan-name "住宅ローン"
```

### 2. OCR自動抽出モード

```bash
python main.py <画像ファイルパス> [オプション]

オプション:
  --output <CSVファイルパス>    出力CSVファイル名（デフォルト: loan_payment.csv）
  --loan-name <ローン名>        ローン名を補助科目に設定
```

例:
```bash
python main.py sample_images/loan_statement.jpg
python main.py statement.jpg --output 2024_01_payment.csv --loan-name "住宅ローン"
```

### 3. 複数月データの一括生成（Claude Code）

償還予定表から複数月のデータを抽出する場合：

1. Claude Codeで画像を読み込み、表データを解析
2. Claudeが抽出したデータでPythonスクリプトを生成（例：`extract_2025_data.py`）
3. スクリプトを実行してCSVを生成

```bash
python extract_2025_data.py
```

詳細は `CLAUDE.md` を参照してください。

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
- **推奨**: 表形式の文書の場合は、Claude Codeによる直接解析または手動入力モード（`--manual`）を使用

### 金額や日付が抽出できない

- `config.py`のパターンを支払明細の形式に合わせて調整
- 抽出されたテキストを確認（実行時に表示されます）
- **推奨**: 手動入力モード（`--manual`）を使用

### 複数月のデータを一括処理したい

- Claude Code (claude.ai/code) を使用して画像から直接データを抽出
- 詳細は `CLAUDE.md` を参照

### Tesseractが見つからない

- Tesseractが正しくインストールされているか確認
- パスが通っているか確認：`tesseract --version`

## ライセンス

MIT License
