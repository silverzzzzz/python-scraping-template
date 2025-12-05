"""ブラウザ操作モジュール"""

import asyncio
from pathlib import Path
from typing import Optional, Dict, Any, List
from playwright.async_api import (
    async_playwright,
    Playwright,
    Browser,
    BrowserContext,
    Page,
    TimeoutError as PlaywrightTimeoutError,
)
from bs4 import BeautifulSoup

from .config import ConfigManager


class BrowserManager:
    """ブラウザの起動、操作、終了を管理するクラス"""

    def __init__(self, config: Optional[ConfigManager] = None):
        """
        初期化
        
        Args:
            config: ConfigManagerインスタンス（デフォルト: 新規作成）
        """
        self.config = config or ConfigManager()
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def start(self) -> None:
        """ブラウザを起動"""
        if self.playwright is None:
            self.playwright = await async_playwright().start()
        
        browser_config = self.config.get_browser_config()
        browser_type_name = browser_config.get("browser_type", "chromium")
        
        # ブラウザタイプを取得
        browser_type_map = {
            "chromium": self.playwright.chromium,
            "firefox": self.playwright.firefox,
            "webkit": self.playwright.webkit,
        }
        browser_type = browser_type_map.get(browser_type_name, self.playwright.chromium)
        
        # ブラウザ起動オプション
        launch_options: Dict[str, Any] = {
            "headless": browser_config.get("headless", True),
        }
        
        # プロキシ設定
        proxy = self.config.get_proxy()
        if proxy:
            launch_options["proxy"] = proxy
        
        self.browser = await browser_type.launch(**launch_options)
        
        # コンテキスト作成オプション
        context_options: Dict[str, Any] = {
            "user_agent": self.config.get_user_agent(),
        }
        
        # ビューポート設定
        viewport = browser_config.get("viewport", {})
        if viewport:
            context_options["viewport"] = {
                "width": viewport.get("width", 1920),
                "height": viewport.get("height", 1080),
            }
        
        # クッキー設定
        cookies = self.config.get_cookies()
        if cookies:
            context_options["storage_state"] = {"cookies": cookies}
        
        self.context = await self.browser.new_context(**context_options)
        self.page = await self.context.new_page()

    async def close(self) -> None:
        """ブラウザを終了"""
        if self.page:
            await self.page.close()
            self.page = None
        
        if self.context:
            await self.context.close()
            self.context = None
        
        if self.browser:
            await self.browser.close()
            self.browser = None
        
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None

    async def __aenter__(self):
        """非同期コンテキストマネージャーのエントリ"""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """非同期コンテキストマネージャーのエグジット"""
        await self.close()

    async def goto(
        self,
        url: str,
        wait_until: str = "load",
        timeout: Optional[int] = None,
    ) -> Page:
        """
        指定URLに移動
        
        Args:
            url: 移動先のURL
            wait_until: 待機条件（load, domcontentloaded, networkidle, commit）
            timeout: タイムアウト（ミリ秒、Noneの場合は設定値を使用）
            
        Returns:
            Pageオブジェクト
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        if timeout is None:
            timeout = self.config.get_timeout("navigation")
        
        await self.page.goto(url, wait_until=wait_until, timeout=timeout)
        return self.page

    async def wait_for_selector(
        self,
        selector: str,
        timeout: Optional[int] = None,
        state: str = "visible",
    ) -> None:
        """
        セレクタが出現するまで待機
        
        Args:
            selector: CSSセレクタまたはXPath
            timeout: タイムアウト（ミリ秒、Noneの場合は設定値を使用）
            state: 待機状態（visible, hidden, attached, detached）
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        if timeout is None:
            timeout = self.config.get_timeout("element_wait")
        
        await self.page.wait_for_selector(selector, timeout=timeout, state=state)

    async def wait_for_network_idle(
        self,
        timeout: Optional[int] = None,
        idle_time: int = 500,
    ) -> None:
        """
        ネットワークがアイドル状態になるまで待機
        
        Args:
            timeout: タイムアウト（ミリ秒、Noneの場合は設定値を使用）
            idle_time: アイドルとみなす時間（ミリ秒）
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        if timeout is None:
            timeout = self.config.get_timeout("network_idle")
        
        try:
            await self.page.wait_for_load_state("networkidle", timeout=timeout)
        except PlaywrightTimeoutError:
            # タイムアウトしても続行
            pass

    async def wait_for_load_state(
        self,
        state: str = "load",
        timeout: Optional[int] = None,
    ) -> None:
        """
        ページの読み込み状態を待機
        
        Args:
            state: 待機状態（load, domcontentloaded, networkidle）
            timeout: タイムアウト（ミリ秒、Noneの場合は設定値を使用）
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        if timeout is None:
            timeout = self.config.get_timeout("navigation")
        
        await self.page.wait_for_load_state(state, timeout=timeout)

    async def screenshot(
        self,
        path: Optional[str] = None,
        full_page: Optional[bool] = None,
        format: Optional[str] = None,
    ) -> bytes:
        """
        スクリーンショットを取得
        
        Args:
            path: 保存パス（Noneの場合は設定値を使用）
            full_page: フルページスクリーンショット（Noneの場合は設定値を使用）
            format: ファイル形式（png, jpeg、Noneの場合は設定値を使用）
            
        Returns:
            スクリーンショットのバイトデータ
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        screenshot_config = self.config.get_screenshot_config()
        
        if path is None:
            default_dir = Path(screenshot_config.get("default_dir", "screenshots"))
            default_dir.mkdir(parents=True, exist_ok=True)
            # タイムスタンプ付きファイル名を生成
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            format = format or screenshot_config.get("format", "png")
            path = str(default_dir / f"screenshot_{timestamp}.{format}")
        
        if full_page is None:
            full_page = screenshot_config.get("full_page", False)
        
        screenshot_bytes = await self.page.screenshot(
            path=path,
            full_page=full_page,
        )
        return screenshot_bytes

    def get_page(self) -> Page:
        """
        現在のPageオブジェクトを取得
        
        Returns:
            Pageオブジェクト
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        return self.page

    def get_context(self) -> BrowserContext:
        """
        現在のBrowserContextオブジェクトを取得
        
        Returns:
            BrowserContextオブジェクト
        """
        if self.context is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        return self.context

    def get_browser(self) -> Browser:
        """
        現在のBrowserオブジェクトを取得
        
        Returns:
            Browserオブジェクト
        """
        if self.browser is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        return self.browser

    async def get_soup(self, parser: str = "html.parser") -> BeautifulSoup:
        """
        現在のページのHTMLを取得してBeautifulSoupオブジェクトを返す
        
        Args:
            parser: パーサー（html.parser, lxml, html5libなど）
            
        Returns:
            BeautifulSoupオブジェクト
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        html = await self.page.content()
        return BeautifulSoup(html, parser)

    async def get_html(self) -> str:
        """
        現在のページのHTMLを取得
        
        Returns:
            HTML文字列
        """
        if self.page is None:
            raise RuntimeError("ブラウザが起動していません。start()を呼び出してください。")
        
        return await self.page.content()

