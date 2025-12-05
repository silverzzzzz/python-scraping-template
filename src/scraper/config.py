"""設定管理モジュール"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml


class ConfigManager:
    """setting.yamlの読み込みと設定管理を行うクラス"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初期化
        
        Args:
            config_path: 設定ファイルのパス（デフォルト: setting.yaml）
        """
        if config_path is None:
            config_path = self._find_config_file()
        
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load_config()

    def _find_config_file(self) -> str:
        """
        設定ファイルを検索
        
        Returns:
            設定ファイルのパス
        """
        # カレントディレクトリから順に検索
        current = Path.cwd()
        for path in [current, current.parent]:
            config_file = path / "setting.yaml"
            if config_file.exists():
                return str(config_file)
        
        # 見つからない場合はカレントディレクトリのsetting.yamlを返す
        return str(current / "setting.yaml")

    def load_config(self) -> None:
        """設定ファイルを読み込む"""
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"設定ファイルが見つかりません: {self.config_path}"
            )
        
        with open(self.config_path, "r", encoding="utf-8") as f:
            self._config = yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """
        設定値を取得（ドット記法対応）
        
        Args:
            key: 設定キー（例: "browser.headless"）
            default: デフォルト値
            
        Returns:
            設定値
        """
        keys = key.split(".")
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value

    def get_browser_config(self) -> Dict[str, Any]:
        """
        ブラウザ設定を取得
        
        Returns:
            ブラウザ設定の辞書
        """
        return self.get("browser", {})

    def get_user_agent(self) -> str:
        """
        User-Agentを取得
        
        Returns:
            User-Agent文字列
        """
        return self.get(
            "user_agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )

    def get_timeout(self, timeout_type: str = "navigation") -> int:
        """
        タイムアウト値を取得
        
        Args:
            timeout_type: タイムアウトの種類（navigation, element_wait, network_idle）
            
        Returns:
            タイムアウト値（ミリ秒）
        """
        timeouts = self.get("timeout", {})
        defaults = {
            "navigation": 30000,
            "element_wait": 10000,
            "network_idle": 5000,
        }
        return timeouts.get(timeout_type, defaults.get(timeout_type, 30000))

    def get_proxy(self) -> Optional[Dict[str, str]]:
        """
        プロキシ設定を取得
        
        Returns:
            プロキシ設定の辞書、またはNone
        """
        proxy = self.get("proxy")
        if proxy and isinstance(proxy, dict):
            return proxy
        return None

    def get_cookies(self) -> list:
        """
        クッキー設定を取得
        
        Returns:
            クッキー設定のリスト
        """
        cookies = self.get("cookies", [])
        if isinstance(cookies, list):
            return cookies
        return []

    def get_screenshot_config(self) -> Dict[str, Any]:
        """
        スクリーンショット設定を取得
        
        Returns:
            スクリーンショット設定の辞書
        """
        return self.get("screenshot", {
            "default_dir": "screenshots",
            "format": "png",
            "full_page": False,
        })

    @property
    def config(self) -> Dict[str, Any]:
        """
        全設定を取得
        
        Returns:
            設定の辞書
        """
        return self._config.copy()

