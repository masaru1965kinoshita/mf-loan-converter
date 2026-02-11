# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

ローン支払明細画像を解析し、マネーフォワードクラウド会計用の仕訳CSVを生成するPythonツール。

### 画像解析の方法

このプロジェクトでは2つの画像解析アプローチがあります：

1. **Claude Code による直接解析（推奨）**
   - Claude Code は画像を直接読み取り、表データを理解できます
   - 表形式の文書でも高精度で数値を抽出可能
   - Readツールで画像を読み込み、Claudeが視覚的にデータを確認
   - 実際の運用では、Claudeが画像を見て値を読み取り、それを基にPythonスクリプトを生成してCSVを作成します

2. **Tesseract OCR（補助的）**
   - `main.py`にはTesseract OCRによる自動抽出機能も実装
   - ただし、表形式の文書では列の区別が困難で精度が低い
   - 単純なレイアウトの支払明細には有効

## 主要コマンド

### 環境セットアップ

```bash
# Tesseract OCR（日本語データ含む）のインストール
brew install tesseract tesseract-lang

# Python依存ライブラリのインストール
pip install -r requirements.txt

# Tesseractの日本語データ確認
tesseract --list-langs | grep jpn
```

### プログラムの実行

#### 1. 手動入力モード（推奨）
画像のOCRが不正確な場合や、値が既知の場合に使用：

```bash
python main.py --manual \
  --date YYYY/MM/DD \
  --principal <元金> \
  --interest <利息> \
  --total <合計> \
  --loan-name "ローン名" \
  --output output.csv
```

例：
```bash
python main.py --manual --date 2025/11/15 --principal 180000 --interest 15000 --loan-name "住宅ローン"
```

#### 2. 画像OCRモード
```bash
python main.py <画像ファイルパス> --output <出力CSV> --loan-name "ローン名"
```

#### 3. 複数月データの一括生成（Claude Code による画像解析）

償還予定表から複数月のデータを抽出する場合：

**ステップ1**: Claude Codeに画像を見せる
```
ユーザー: [画像をアップロード]
昨年（2025年）の支払いデータを全て抽出してください
```

**ステップ2**: Claudeが画像を解析し、データ抽出スクリプトを生成
- Claudeが画像から平成37年（2025年）の全12ヶ月分を読み取る
- `extract_2025_data.py` のようなスクリプトを自動生成
- 読み取った実際の値（元金、利息）をスクリプトに埋め込む

**ステップ3**: スクリプトを実行してCSV生成
```bash
python extract_2025_data.py
```

**実例**: `extract_2025_data.py` は、Claudeが画像から読み取った2025年の12ヶ月分のデータを基に生成されたスクリプトです。

## アーキテクチャ

### ファイル構成

```
.
├── main.py              # メインスクリプト（OCR + CSV生成）
├── config.py            # 設定（勘定科目、OCRパラメータ、正規表現パターン）
├── requirements.txt     # Python依存ライブラリ
├── extract_2025_data.py # 複数月データ生成スクリプト例
└── sample_images/       # テスト用画像ディレクトリ
```

### 主要モジュール

#### `main.py`
- **画像前処理**: OpenCVでグレースケール化、ノイズ除去、二値化
- **OCR処理**: Tesseractで日本語テキスト抽出
- **テキスト解析**: 正規表現で支払日・元金・利息を抽出
- **CSV生成**: マネーフォワードクラウドの複式仕訳形式で出力

#### `config.py`
- **勘定科目マッピング**:
  - `principal`: 長期借入金
  - `interest`: 支払利息
  - `bank`: 普通預金
- **正規表現パターン**: 日付と金額の抽出パターン
- **OCR設定**: Tesseractの言語とPSMモード

### CSV出力形式

マネーフォワードクラウドの仕訳インポート形式（複式仕訳）：

**1行目**: 借方=長期借入金(元金)、貸方=普通預金(合計)
**2行目**: 借方=支払利息(利息)、貸方=空欄

各支払いで2行の仕訳データを生成。

## 重要な注意点

### 日付形式の変換

このプロジェクトで扱う償還予定表は、平成時代に作成された文書で平成の年号を使用している場合があります：

- **平成37年 = 2025年**（実際は令和7年だが、文書では平成の連番を継続）
- **平成38年 = 2026年**（実際は令和8年）

平成31年（2019年）以降も平成の年号が継続されている前提で計算：
```
平成年 = 西暦年 - 1988
西暦年 = 平成年 + 1988
```

### 推奨ワークフロー：Claude Code による画像解析

複数月のデータを抽出する場合の推奨手順：

1. **画像をClaude Codeで読み込む**
   ```python
   # Read tool で画像ファイルを読み込む
   Read(file_path="/path/to/loan_statement.jpg")
   ```

2. **Claudeが画像から表データを直接読み取る**
   - Claudeは表の構造を理解し、各行のデータを正確に抽出
   - 日付、元金、利息、合計などの値を識別

3. **抽出したデータでPythonスクリプトを生成**
   - `extract_YYYY_data.py` のような形式でスクリプトを作成
   - 読み取った全データを配列として定義
   - CSV生成ロジックを実装

4. **スクリプトを実行してCSV生成**
   ```bash
   python extract_2025_data.py
   ```

この方法により、OCRの精度問題を回避し、表形式の文書から確実にデータを抽出できます。

### OCRの制限

- Tesseract OCRは表形式の文書では列の区別が困難で精度が低い
- 単発の支払明細には手動入力モード（`--manual`）の使用を推奨
- 複数月データの場合は、Claude Codeによる画像解析を推奨

### カスタマイズ

勘定科目を変更する場合は `config.py` の `ACCOUNT_MAPPING` を編集：

```python
ACCOUNT_MAPPING = {
    'principal': '長期借入金',  # 元金の勘定科目
    'interest': '支払利息',      # 利息の勘定科目
    'bank': '普通預金'           # 銀行口座の勘定科目
}
```

## マネーフォワードクラウドへのインポート

1. マネーフォワードクラウド会計にログイン
2. 「仕訳帳」→「インポート」
3. 生成されたCSVファイルをアップロード
4. データ確認後、登録

## トラブルシューティング

### Tesseractが見つからない
```bash
brew install tesseract tesseract-lang
tesseract --version
```

### 日本語データがない
```bash
tesseract --list-langs | grep jpn
# jpn, jpn_vert が表示されない場合
brew reinstall tesseract-lang
```

### OCRが失敗する
- 画像の解像度を上げる（300dpi以上推奨）
- 手動入力モード（`--manual`）を使用

### Python依存関係エラー
Python 3.7を使用する場合、互換性のあるバージョンが`requirements.txt`に指定されています。
