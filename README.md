# Pythonスクレイピングテンプレート

Playwrightを使用したPythonスクレイピングテンプレートです。ブラウザの立ち上げ、ページの待機など、どのプロジェクトでも使用できる汎用的な関数やクラスを提供します。

## 特徴

- Playwrightを使用したモダンなブラウザ自動化
- YAMLファイルによる設定管理（User-Agent、タイムアウト、プロキシなど）
- 汎用的なブラウザ操作クラス（起動、待機、スクリーンショットなど）
- uvによる高速なパッケージ管理

## セットアップ

### 前提条件

- Python 3.10以上
- uv（パッケージマネージャー）


### プロジェクトのセットアップ

1. リポジトリをクローンまたはダウンロード

2. 依存関係のインストール

```bash
uv sync
```

3. Playwrightブラウザのインストール

```bash
uv run playwright install
```

または、特定のブラウザのみインストールする場合：

```bash
# Chromiumのみ
uv run playwright install chromium

# Firefoxのみ
uv run playwright install firefox

# WebKitのみ
uv run playwright install webkit
```

## 設定

`setting.yaml`ファイルで各種設定を行います。

### 主な設定項目

- **browser**: ブラウザ設定（ヘッドレスモード、ブラウザタイプ、ビューポートサイズ）
- **user_agent**: User-Agent文字列
- **timeout**: 各種タイムアウト設定（ページ読み込み、要素待機、ネットワークアイドル）
- **proxy**: プロキシ設定（オプション）
- **cookies**: クッキー設定（オプション）
- **screenshot**: スクリーンショット設定（オプション）

詳細は`setting.yaml`を参照してください。

## 使用方法

### 基本的な使用例

```python
import asyncio
from src.scraper import BrowserManager

async def main():
    # コンテキストマネージャーを使用（推奨）
    async with BrowserManager() as browser:
        # ページに移動
        await browser.goto("https://example.com")
        
        # 要素が出現するまで待機
        await browser.wait_for_selector("h1")
        
        # ページの内容を取得
        page = browser.get_page()
        title = await page.title()
        print(f"ページタイトル: {title}")
        
        # スクリーンショットを取得
        await browser.screenshot("example.png")

if __name__ == "__main__":
    asyncio.run(main())
```

### 手動でブラウザを管理する場合

```python
import asyncio
from src.scraper import BrowserManager

async def main():
    browser = BrowserManager()
    
    try:
        # ブラウザを起動
        await browser.start()
        
        # ページに移動
        await browser.goto("https://example.com")
        
        # ネットワークがアイドルになるまで待機
        await browser.wait_for_network_idle()
        
        # スクリーンショットを取得
        await browser.screenshot()
        
    finally:
        # ブラウザを終了
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
```

### BeautifulSoupを使用する場合

```python
import asyncio
from src.scraper import BrowserManager

async def main():
    async with BrowserManager() as browser:
        await browser.goto("https://example.com")
        
        # BeautifulSoupオブジェクトを取得
        soup = await browser.get_soup()
        
        # HTMLをパースして要素を取得
        title = soup.find("h1")
        if title:
            print(f"タイトル: {title.text}")
        
        # 複数の要素を取得
        links = soup.find_all("a")
        for link in links:
            print(f"リンク: {link.get('href')}")

if __name__ == "__main__":
    asyncio.run(main())
```

### 設定をカスタマイズする場合

```python
import asyncio
from src.scraper import BrowserManager, ConfigManager

async def main():
    # カスタム設定ファイルを指定
    config = ConfigManager("custom_setting.yaml")
    
    async with BrowserManager(config) as browser:
        await browser.goto("https://example.com")
        # ...

if __name__ == "__main__":
    asyncio.run(main())
```

## 主要なメソッド

### BrowserManager

- `start()`: ブラウザを起動
- `close()`: ブラウザを終了
- `goto(url, wait_until, timeout)`: 指定URLに移動
- `wait_for_selector(selector, timeout, state)`: セレクタが出現するまで待機
- `wait_for_network_idle(timeout, idle_time)`: ネットワークがアイドルになるまで待機
- `wait_for_load_state(state, timeout)`: ページの読み込み状態を待機
- `screenshot(path, full_page, format)`: スクリーンショットを取得
- `get_soup(parser)`: 現在のページのHTMLを取得してBeautifulSoupオブジェクトを返す
- `get_html()`: 現在のページのHTMLを取得
- `get_page()`: 現在のPageオブジェクトを取得
- `get_context()`: 現在のBrowserContextオブジェクトを取得
- `get_browser()`: 現在のBrowserオブジェクトを取得

### ConfigManager

- `get(key, default)`: 設定値を取得（ドット記法対応）
- `get_browser_config()`: ブラウザ設定を取得
- `get_user_agent()`: User-Agentを取得
- `get_timeout(timeout_type)`: タイムアウト値を取得
- `get_proxy()`: プロキシ設定を取得
- `get_cookies()`: クッキー設定を取得
- `get_screenshot_config()`: スクリーンショット設定を取得

## プロジェクト構造

```
python-scraping-template/
├── src/
│   └── scraper/
│       ├── __init__.py
│       ├── browser.py      # ブラウザ操作クラス
│       └── config.py        # 設定管理クラス
├── setting.yaml             # 設定ファイル
├── pyproject.toml           # 依存関係定義
└── README.md
```

## トラブルシューティング

### Playwrightブラウザがインストールされない場合

```bash
# システムの依存関係をインストール（Linux）
uv run playwright install-deps

# または、ブラウザを手動でインストール
uv run playwright install chromium
```

### Windowsでブラウザが起動しない場合

Playwrightのブラウザが正しくインストールされているか確認してください：

```bash
uv run playwright install chromium
```

## ライセンス

このプロジェクトのライセンスはLICENSEファイルを参照してください。

