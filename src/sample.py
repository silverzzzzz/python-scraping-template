"""Yahoo! JAPANにアクセスして最下部までスクロールするサンプルスクリプト"""

import asyncio
from scraper.browser import BrowserManager


async def scroll_to_bottom(page):
    """
    ページの最下部までスクロール
    
    Args:
        page: PlaywrightのPageオブジェクト
    """
    # 現在のスクロール位置を取得
    previous_height = await page.evaluate("document.body.scrollHeight")
    
    while True:
        # ページの最下部までスクロール
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        
        # ページの読み込みを待つ
        await asyncio.sleep(1)
        
        # 新しいスクロール位置を取得
        current_height = await page.evaluate("document.body.scrollHeight")
        
        # スクロール位置が変わらなければ最下部に到達したと判断
        if current_height == previous_height:
            break
        
        previous_height = current_height


async def main():
    """メイン処理"""
    url = "https://www.yahoo.co.jp/"
    
    # BrowserManagerをコンテキストマネージャーとして使用
    async with BrowserManager() as browser:
        print(f"{url} にアクセス中...")
        
        # ページに移動
        await browser.goto(url, wait_until="networkidle")
        
        print("最下部までスクロール中...")
        
        # 最下部までスクロール
        await scroll_to_bottom(browser.get_page())
        
        print("スクロール完了。終了します。")


if __name__ == "__main__":
    asyncio.run(main())

