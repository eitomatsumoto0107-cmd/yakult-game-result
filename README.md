# 東京ヤクルトスワローズ 直近20試合結果

NPB公式サイトから東京ヤクルトスワローズの試合結果をスクレイピングし、直近20試合を一覧表示するWebアプリです。

## 機能

- 直近20試合の結果を一覧表示（勝敗・スコア・球場・責任投手）
- 勝利 / 敗北 / 引分の集計表示
- 更新ボタンで最新データを取得

## 技術スタック

- **Backend**: Python / Flask
- **Scraping**: requests / BeautifulSoup4 / lxml
- **Frontend**: HTML / CSS / JavaScript（バニラ）

## セットアップ

### 必要環境

- Python 3.9 以上

### インストール・起動

```bash
pip3 install -r requirements.txt
python3 app.py
```

ブラウザで http://localhost:8080 を開く。

## データソース

[NPB公式サイト](https://npb.jp/) の月別日程・結果ページをスクレイピングしています。
