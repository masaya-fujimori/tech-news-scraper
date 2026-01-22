#!/usr/bin/env python3
"""
テック記事スクレイパー（改善版）
Hacker News, Zenn, Qiitaから最近の人気記事を収集し、トップ10をランキング表示します。
APIを使用してより確実に取得します。
"""

import asyncio
import json
from datetime import datetime
from typing import List, Dict
from playwright.async_api import async_playwright, Page
import requests
import re


class Article:
    """記事を表すクラス"""
    def __init__(self, title: str, url: str, score: int, source: str, metadata: Dict = None):
        self.title = title
        self.url = url
        self.score = score  # いいね数、ポイント数など
        self.source = source
        self.metadata = metadata or {}
    
    def __repr__(self):
        return f"Article(title='{self.title[:50]}...', score={self.score}, source={self.source})"
    
    def to_dict(self):
        return {
            'title': self.title,
            'url': self.url,
            'score': self.score,
            'source': self.source,
            'metadata': self.metadata
        }


class TechNewsScraper:
    """テックニュースをスクレイピングするクラス"""
    
    def __init__(self):
        self.articles: List[Article] = []
    
    async def scrape_hackernews(self, page: Page) -> List[Article]:
        """Hacker Newsから記事を取得"""
        print("🔍 Hacker Newsから記事を取得中...")
        articles = []
        
        try:
            await page.goto('https://news.ycombinator.com/', wait_until='domcontentloaded', timeout=30000)
            await page.wait_for_selector('.athing', timeout=10000)
            
            # 記事要素を取得
            story_elements = await page.query_selector_all('.athing')
            
            for story in story_elements[:15]:  # 上位15件取得
                try:
                    # タイトルとURLを取得
                    title_elem = await story.query_selector('.titleline > a')
                    if not title_elem:
                        continue
                    
                    title = await title_elem.inner_text()
                    url = await title_elem.get_attribute('href')
                    
                    # 相対URLの場合は絶対URLに変換
                    if url and url.startswith('item?id='):
                        url = f'https://news.ycombinator.com/{url}'
                    
                    # スコア要素を取得（次の兄弟要素）
                    story_id = await story.get_attribute('id')
                    score_elem = await page.query_selector(f'#score_{story_id}')
                    
                    score = 0
                    if score_elem:
                        score_text = await score_elem.inner_text()
                        score_match = re.search(r'(\d+)', score_text)
                        if score_match:
                            score = int(score_match.group(1))
                    
                    articles.append(Article(
                        title=title,
                        url=url or '',
                        score=score,
                        source='Hacker News'
                    ))
                except Exception as e:
                    continue
            
            print(f"  ✅ Hacker Newsから{len(articles)}件の記事を取得")
        except Exception as e:
            print(f"  ❌ Hacker Newsの取得に失敗: {e}")
        
        return articles
    
    def scrape_qiita_api(self) -> List[Article]:
        """Qiita APIから記事を取得"""
        print("🔍 Qiitaから記事を取得中...")
        articles = []
        
        try:
            # Qiita API v2を使用
            url = 'https://qiita.com/api/v2/items'
            params = {
                'page': 1,
                'per_page': 15,
                'query': 'stocks:>10'  # いいねが10以上の記事
            }
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                items = response.json()
                for item in items[:15]:
                    articles.append(Article(
                        title=item.get('title', ''),
                        url=item.get('url', ''),
                        score=item.get('likes_count', 0),
                        source='Qiita',
                        metadata={
                            'tags': [tag['name'] for tag in item.get('tags', [])],
                            'created_at': item.get('created_at', '')
                        }
                    ))
                
                print(f"  ✅ Qiitaから{len(articles)}件の記事を取得")
            else:
                print(f"  ⚠️  Qiita APIのレスポンスエラー: {response.status_code}")
        except Exception as e:
            print(f"  ❌ Qiitaの取得に失敗: {e}")
        
        return articles
    
    async def scrape_zenn(self, page: Page) -> List[Article]:
        """Zennから記事を取得（スクレイピング）"""
        print("🔍 Zennから記事を取得中...")
        articles = []
        
        try:
            # トレンドページではなく、新しい記事のページに
            await page.goto('https://zenn.dev/', wait_until='networkidle', timeout=30000)
            await page.wait_for_timeout(3000)  # JavaScriptの実行を待つ
            
            # より具体的なセレクタで記事を取得
            # Zennの記事カードを探す
            article_cards = await page.query_selector_all('article')
            
            seen_titles = set()
            for card in article_cards:
                try:
                    # 記事へのリンクを探す
                    links = await card.query_selector_all('a')
                    
                    for link in links:
                        href = await link.get_attribute('href')
                        if not href or '/articles/' not in href:
                            continue
                        
                        # タイトル要素を探す
                        title_text = await link.inner_text()
                        title_text = title_text.strip()
                        
                        # 有効なタイトルかチェック
                        if len(title_text) < 10 or len(title_text) > 200:
                            continue
                        
                        if title_text in seen_titles:
                            continue
                        
                        seen_titles.add(title_text)
                        
                        # URLを生成
                        if href.startswith('/'):
                            url = f'https://zenn.dev{href}'
                        elif href.startswith('http'):
                            url = href
                        else:
                            continue
                        
                        # いいね数を取得（近くのテキストから）
                        card_text = await card.inner_text()
                        score = 0
                        
                        # 「123 いいね」のようなパターンを探す
                        like_patterns = [
                            r'(\d+)\s*いいね',
                            r'(\d+)\s*👍',
                            r'(\d+)\s*♥',
                            r'like[s]?\s*(\d+)',
                        ]
                        
                        for pattern in like_patterns:
                            match = re.search(pattern, card_text, re.IGNORECASE)
                            if match:
                                score = int(match.group(1))
                                break
                        
                        articles.append(Article(
                            title=title_text,
                            url=url,
                            score=score,
                            source='Zenn'
                        ))
                        
                        if len(articles) >= 15:
                            break
                    
                    if len(articles) >= 15:
                        break
                        
                except Exception as e:
                    continue
            
            print(f"  ✅ Zennから{len(articles)}件の記事を取得")
        except Exception as e:
            print(f"  ❌ Zennの取得に失敗: {e}")
        
        return articles
    
    async def scrape_all(self):
        """すべてのソースから記事を取得"""
        print("\n" + "="*60)
        print("📰 テック記事スクレイピング開始")
        print("="*60 + "\n")
        
        # QiitaはAPIで取得（非同期でない）
        qiita_articles = self.scrape_qiita_api()
        self.articles.extend(qiita_articles)
        
        # Hacker NewsとZennはPlaywrightで取得
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            pages = [await context.new_page() for _ in range(2)]
            
            try:
                results = await asyncio.gather(
                    self.scrape_hackernews(pages[0]),
                    self.scrape_zenn(pages[1]),
                    return_exceptions=True
                )
                
                for result in results:
                    if isinstance(result, list):
                        self.articles.extend(result)
                    elif isinstance(result, Exception):
                        print(f"  ⚠️  エラー: {result}")
                
            finally:
                await browser.close()
        
        print(f"\n✅ 合計 {len(self.articles)} 件の記事を取得しました\n")
    
    def get_top_articles(self, n: int = 10) -> List[Article]:
        """スコアでソートしてトップN件を返す"""
        sorted_articles = sorted(self.articles, key=lambda x: x.score, reverse=True)
        return sorted_articles[:n]
    
    def display_ranking(self, n: int = 10):
        """ランキングを表示"""
        top_articles = self.get_top_articles(n)
        
        print("="*60)
        print(f"🏆 話題のテック記事 TOP {n}")
        print("="*60 + "\n")
        
        for i, article in enumerate(top_articles, 1):
            print(f"{i}. 【{article.source}】 スコア: {article.score}")
            print(f"   {article.title}")
            print(f"   {article.url}")
            if article.metadata.get('tags'):
                print(f"   タグ: {', '.join(article.metadata['tags'][:5])}")
            print()
        
        print("="*60)
        
        # 統計情報を表示
        print("\n📊 統計情報:")
        sources = {}
        for article in self.articles:
            sources[article.source] = sources.get(article.source, 0) + 1
        
        for source, count in sources.items():
            print(f"  • {source}: {count}件")
        print()
    
    def save_to_json(self, filename: str = 'tech_news.json'):
        """結果をJSONファイルに保存"""
        data = {
            'scraped_at': datetime.now().isoformat(),
            'total_articles': len(self.articles),
            'articles': [article.to_dict() for article in self.articles]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"💾 結果を {filename} に保存しました")
    
    def generate_html(self, filename: str = 'tech_news.html'):
        """結果をHTMLファイルに保存"""
        top_articles = self.get_top_articles(30)  # トップ30を表示
        scraped_time = datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
        
        # 統計情報を計算
        sources = {}
        for article in self.articles:
            sources[article.source] = sources.get(article.source, 0) + 1
        
        # ソースごとの色を定義
        source_colors = {
            'Hacker News': '#ff6600',
            'Qiita': '#55c500',
            'Zenn': '#3ea8ff'
        }
        
        html_content = f'''<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🏆 話題のテック記事ランキング</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Hiragino Sans", "Hiragino Kaku Gothic ProN", Meiryo, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        
        header {{
            text-align: center;
            color: white;
            margin-bottom: 40px;
            padding: 40px 20px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        }}
        
        h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
        }}
        
        .subtitle {{
            font-size: 1.1em;
            opacity: 0.9;
            margin-top: 10px;
        }}
        
        .stats {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin-top: 20px;
            flex-wrap: wrap;
        }}
        
        .stat-item {{
            background: rgba(255, 255, 255, 0.2);
            padding: 10px 20px;
            border-radius: 10px;
            font-weight: bold;
        }}
        
        .articles-grid {{
            display: grid;
            gap: 20px;
        }}
        
        .article-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            position: relative;
            overflow: hidden;
        }}
        
        .article-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
        }}
        
        .article-rank {{
            position: absolute;
            top: -10px;
            left: -10px;
            width: 60px;
            height: 60px;
            background: linear-gradient(135deg, #ffd700, #ffed4e);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
        }}
        
        .article-rank.gold {{
            background: linear-gradient(135deg, #ffd700, #ffed4e);
        }}
        
        .article-rank.silver {{
            background: linear-gradient(135deg, #c0c0c0, #e8e8e8);
        }}
        
        .article-rank.bronze {{
            background: linear-gradient(135deg, #cd7f32, #e8a87c);
        }}
        
        .article-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            flex-wrap: wrap;
            gap: 10px;
        }}
        
        .source-badge {{
            display: inline-block;
            padding: 6px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
            color: white;
            text-transform: uppercase;
        }}
        
        .score {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 1.1em;
            font-weight: bold;
            color: #ff6b6b;
        }}
        
        .article-title {{
            font-size: 1.3em;
            font-weight: bold;
            margin-bottom: 15px;
            line-height: 1.4;
            color: #2c3e50;
        }}
        
        .article-link {{
            color: #3498db;
            text-decoration: none;
            word-break: break-all;
            font-size: 0.9em;
            display: block;
            margin-bottom: 10px;
        }}
        
        .article-link:hover {{
            text-decoration: underline;
        }}
        
        .tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 12px;
        }}
        
        .tag {{
            background: #f0f0f0;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            color: #666;
        }}
        
        .footer {{
            text-align: center;
            color: white;
            margin-top: 40px;
            padding: 20px;
            opacity: 0.8;
        }}
        
        @media (max-width: 768px) {{
            h1 {{
                font-size: 1.8em;
            }}
            
            .article-card {{
                padding: 20px;
            }}
            
            .article-title {{
                font-size: 1.1em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🏆 話題のテック記事ランキング</h1>
            <div class="subtitle">最新のトレンド記事をチェック</div>
            <div class="stats">
'''
        
        for source, count in sources.items():
            html_content += f'                <div class="stat-item">{source}: {count}件</div>\n'
        
        html_content += f'''            </div>
            <div class="stat-item" style="margin-top: 10px;">取得日時: {scraped_time}</div>
        </header>
        
        <div class="articles-grid">
'''
        
        for i, article in enumerate(top_articles, 1):
            rank_class = 'gold' if i == 1 else 'silver' if i == 2 else 'bronze' if i == 3 else ''
            source_color = source_colors.get(article.source, '#666')
            
            html_content += f'''            <div class="article-card">
                <div class="article-rank {rank_class}">{i}</div>
                <div class="article-header">
                    <span class="source-badge" style="background-color: {source_color};">{article.source}</span>
                    <span class="score">❤️ {article.score}</span>
                </div>
                <div class="article-title">{article.title}</div>
                <a href="{article.url}" target="_blank" class="article-link" rel="noopener noreferrer">
                    🔗 {article.url}
                </a>
'''
            
            if article.metadata.get('tags'):
                html_content += '                <div class="tags">\n'
                for tag in article.metadata['tags'][:5]:
                    html_content += f'                    <span class="tag">#{tag}</span>\n'
                html_content += '                </div>\n'
            
            html_content += '            </div>\n'
        
        html_content += f'''        </div>
        
        <div class="footer">
            <p>総記事数: {len(self.articles)}件 | トップ{len(top_articles)}件を表示</p>
            <p style="margin-top: 10px;">Tech News Scraper - Powered by Playwright</p>
        </div>
    </div>
</body>
</html>
'''
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"🌐 HTMLファイルを {filename} に保存しました")


async def main():
    scraper = TechNewsScraper()
    
    # すべてのソースからスクレイピング
    await scraper.scrape_all()
    
    # トップ10を表示
    scraper.display_ranking(10)
    
    # JSONファイルに保存
    scraper.save_to_json()
    
    # HTMLファイルに保存
    scraper.generate_html()


if __name__ == '__main__':
    asyncio.run(main())
