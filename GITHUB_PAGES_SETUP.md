# 🚀 GitHub Pages セットアップガイド

このガイドでは、GitHub Pagesで自動更新されるテック記事ランキングサイトを公開する手順を説明します。

## 📋 前提条件

- ✅ GitHubアカウント
- ✅ リポジトリが作成済み（`tech-news-scraper`）
- ✅ コードがpush済み

## 🎯 セットアップ手順

### ステップ1: GitHub Pagesを有効化

1. **GitHubリポジトリにアクセス**
   - https://github.com/masaya-fujimori/tech-news-scraper

2. **Settingsタブを開く**
   - リポジトリのメニューから「Settings」をクリック

3. **Pagesセクションに移動**
   - 左側のサイドバーから「Pages」をクリック

4. **ソースを設定**
   - 「Source」のドロップダウンで **「Deploy from a branch」** を選択
   - 「Branch」で以下を選択：
     - ブランチ: **`gh-pages`**
     - フォルダ: **`/ (root)`**
   - 「Save」ボタンをクリック

5. **確認**
   - 数分後、ページ上部に以下のようなメッセージが表示されます：
     ```
     Your site is live at https://masaya-fujimori.github.io/tech-news-scraper/
     ```

### ステップ2: 初回のワークフロー実行

GitHub Actionsが `gh-pages` ブランチを自動作成するため、最初に一度実行する必要があります。

#### 方法1: 自動実行（push時）

```bash
# 何か変更をpushする（既にworkflowファイルがあるので自動実行される）
git add .
git commit -m "feat: Add GitHub Actions workflow"
git push
```

#### 方法2: 手動実行

1. GitHubリポジトリの **「Actions」** タブを開く
2. 左側のワークフロー一覧から **「📰 Tech News Scraper & Deploy」** を選択
3. 右上の **「Run workflow」** ボタンをクリック
4. ブランチを選択（通常は `main`）
5. **「Run workflow」** をクリックして実行

### ステップ3: 実行結果の確認

1. **Actionsタブで進行状況を確認**
   - 各ステップの実行状況がリアルタイムで表示されます
   - ✅ すべてのステップが緑色になれば成功

2. **gh-pagesブランチの確認**
   - リポジトリのブランチ一覧に `gh-pages` が作成されます
   - このブランチに `tech_news.html` などがデプロイされます

3. **公開サイトにアクセス**
   - https://masaya-fujimori.github.io/tech-news-scraper/
   - 美しいランキングページが表示されます！🎉

## 🔄 自動更新スケジュール

設定完了後、以下のタイミングで自動更新されます：

- ⏰ **毎日午前9時（日本時間）** に自動実行
- 🔄 **mainブランチへのpush時** に自動実行
- 🖱️ **手動実行** も可能（Actionsタブから）

## 🎨 公開されるコンテンツ

GitHub Pagesでは以下のファイルが公開されます：

- `index.html` - エントリーポイント（tech_news.htmlへリダイレクト）
- `tech_news.html` - メインのランキングページ
- `tech_news.json` - 記事データ（API的に使用可能）
- `tech_news_preview.png` - プレビュー画像
- `README.md` - プロジェクト説明

## 🐛 トラブルシューティング

### "gh-pages branch not found" エラー

**原因:** GitHub Actionsがまだ一度も実行されていない

**解決策:**
1. Actionsタブから手動実行
2. または、何か変更をpushしてワークフローをトリガー

### ワークフローが失敗する

**確認事項:**
1. リポジトリの「Settings」→「Actions」→「General」で、
   「Workflow permissions」が「Read and write permissions」になっているか確認
2. Actionsタブでエラーログを確認

### サイトが404エラー

**原因:** GitHub Pagesの設定が正しくない

**解決策:**
1. Settings → Pages で `gh-pages` ブランチが選択されているか確認
2. 数分待ってから再度アクセス（デプロイには時間がかかる場合があります）

## 📊 動作確認

すべて正常に動作している場合：

✅ Actionsタブでワークフローが成功（緑のチェックマーク）
✅ gh-pagesブランチが存在
✅ https://masaya-fujimori.github.io/tech-news-scraper/ にアクセスできる
✅ 毎日自動更新される

## 🎉 完了！

これで、毎日自動更新されるテック記事ランキングサイトの公開が完了しました！

URLをシェアして、最新のテックニュースを共有しましょう：
**https://masaya-fujimori.github.io/tech-news-scraper/**
