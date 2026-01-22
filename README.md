# テック記事スクレイパー

最近話題になっているテック記事を複数のメディアから収集し、スコア順にランキング表示するPythonプログラムです。

## 🌐 ライブデモ

**GitHub Pagesで公開中！**

👉 **https://masaya-fujimori.github.io/tech-news-scraper/**

毎日自動更新されます（午前9時 JST）

## 対応メディア

1. **Hacker News** - グローバルで人気のテックニュースサイト
2. **Zenn** - 日本の技術記事プラットフォーム
3. **Qiita** - 日本の技術記事プラットフォーム

## 機能

- 3つのメディアから最新の人気記事を並行スクレイピング
- スコア（いいね数、ポイント数）でランキング化
- トップ10の記事を見やすく表示
- 結果をJSONファイルに保存
- **🌐 美しいWebページ（HTML）を自動生成**
- **🤖 GitHub Actionsで毎日自動更新**
- **📄 GitHub Pagesで公開**

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 2. Playwrightブラウザのインストール

```bash
playwright install chromium
```

## 使い方

```bash
python3 tech_news_scraper.py
```

実行すると以下の動作を行います：

1. Hacker News、Zenn、Qiitaから記事を取得
2. スコア順にソートしてトップ10を表示
3. 結果を`tech_news.json`に保存
4. **美しいランキングページ`tech_news.html`を生成**

### Webページで閲覧する

```bash
# 簡易HTTPサーバーを起動
python3 -m http.server 8080

# ブラウザで以下にアクセス
# http://localhost:8080/tech_news.html
```

または、生成された`tech_news.html`を直接ブラウザで開いてください。

### HTMLページの特徴

- 📱 レスポンシブデザイン（スマホ対応）
- 🎨 グラデーション背景と美しいカードレイアウト
- 🏅 トップ3には金・銀・銅のバッジ
- 🎯 ソース別に色分けされたバッジ
- 🏷️ タグ表示（Qiitaの記事）
- ✨ ホバーエフェクト

## 出力例

### コンソール出力

```
==============================================================
🏆 話題のテック記事 TOP 10
==============================================================

1. 【Hacker News】 スコア: 523
   Show HN: I built a new programming language
   https://news.ycombinator.com/item?id=123456

2. 【Zenn】 スコア: 342
   React 19の新機能を完全解説
   https://zenn.dev/username/articles/react19-features

...
```

### Webページ出力

実行後、`tech_news.html`が生成されます。このファイルをブラウザで開くと、美しいランキングページが表示されます。

![プレビュー](tech_news_preview.png)

**特徴:**
- 🎨 グラデーション背景と洗練されたデザイン
- 🏅 1位〜3位には金・銀・銅のバッジ表示
- 🎯 ソース別に色分けされたバッジ（Hacker News: オレンジ、Qiita: グリーン、Zenn: ブルー）
- 🏷️ Qiita記事のタグ表示
- 📱 レスポンシブデザイン対応
- ✨ ホバー時のアニメーション効果

## カスタマイズ

スクリプトを編集して以下をカスタマイズできます：

- **表示件数の変更**: `scraper.display_ranking(20)` のように数値を変更
- **タイムアウト設定**: `timeout=30000` の値を調整
- **ヘッドレスモード**: `headless=False` でブラウザを表示

## 注意事項

- スクレイピングは各サイトの利用規約を遵守してください
- 頻繁なアクセスはサーバーに負荷をかけるため、適切な間隔を空けて実行してください
- サイトの構造変更により、スクレイピングが失敗する可能性があります

## トラブルシューティング

### ブラウザが起動しない場合

```bash
playwright install chromium
```

### タイムアウトエラーが発生する場合

ネットワーク環境が遅い場合は、スクリプト内のタイムアウト値を増やしてください：

```python
await page.goto('https://...', timeout=60000)  # 60秒に変更
```

## 🤖 GitHub Actions（自動更新）

このプロジェクトは GitHub Actions を使用して自動更新されます。

### 更新スケジュール

- **毎日午前9時（日本時間）** に自動実行
- **手動実行も可能**（GitHub のActions タブから）
- **mainブランチへのpush時**にも実行

### ワークフローの内容

1. 📥 リポジトリをチェックアウト
2. 🐍 Python環境のセットアップ
3. 🎭 Playwrightブラウザのインストール
4. 🔍 記事スクレイピング実行
5. 🚀 GitHub Pagesへ自動デプロイ

### 手動実行方法

1. GitHubリポジトリの「Actions」タブを開く
2. 左側の「📰 Tech News Scraper & Deploy」を選択
3. 右側の「Run workflow」ボタンをクリック
4. 「Run workflow」を確認

### デプロイ先

生成されたHTMLは `gh-pages` ブランチにデプロイされ、GitHub Pagesで公開されます。

## 🌐 GitHub Pages セットアップ

### 初回設定（必須）

1. GitHubリポジトリの「Settings」タブを開く
2. 左側のメニューから「Pages」を選択
3. 「Source」で **「Deploy from a branch」** を選択
4. 「Branch」で **`gh-pages`** ブランチと **`/ (root)`** を選択
5. 「Save」をクリック

数分後、以下のURLでアクセス可能になります：
**https://masaya-fujimori.github.io/tech-news-scraper/**

## ライセンス

MIT License
