import os
import json
import urllib.request
import urllib.error
from dataclasses import dataclass
from typing import Optional

@dataclass
class TelegramSendResult:
    success: bool
    status_code: Optional[int]
    error_type: Optional[str]
    message: str
    retry_after: Optional[int]

class TelegramSender:
    """
    Sends pre-formatted HTML messages to Telegram.
    Strictly handles transport only. No parsing or mutating of data.
    """
    def __init__(self):
        self.bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.environ.get("TELEGRAM_CHAT_ID")
        self.timeout = 10

    def send(self, html_message: str) -> TelegramSendResult:
        if not self.bot_token:
            return TelegramSendResult(
                success=False, status_code=None, error_type="MISSING_ENV",
                message="TELEGRAM_BOT_TOKEN is missing.", retry_after=None
            )
        if not self.chat_id:
            return TelegramSendResult(
                success=False, status_code=None, error_type="MISSING_ENV",
                message="TELEGRAM_CHAT_ID is missing.", retry_after=None
            )

        # Do not log or print the bot token
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": html_message,
            "parse_mode": "HTML"
        }
        
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                status_code = response.getcode()
                return TelegramSendResult(
                    success=True, status_code=status_code, error_type=None,
                    message="Message sent successfully.", retry_after=None
                )
        except urllib.error.HTTPError as e:
            status_code = e.code
            error_type = f"HTTP_{status_code}"
            retry_after = None
            
            # Prevent token leaking by not including the URL or raw exception safely
            safe_message = f"Telegram API error {status_code}: {e.reason}"

            if status_code == 429:
                # Try to extract retry_after from headers
                retry_header = e.headers.get('Retry-After')
                if retry_header and retry_header.isdigit():
                    retry_after = int(retry_header)
                safe_message = "Too Many Requests."
                
            return TelegramSendResult(
                success=False, status_code=status_code, error_type=error_type,
                message=safe_message, retry_after=retry_after
            )
        except urllib.error.URLError as e:
            # Network error or timeout
            safe_message = f"Network Error: {str(e.reason)}"
            return TelegramSendResult(
                success=False, status_code=None, error_type="NETWORK_ERROR",
                message=safe_message, retry_after=None
            )
        except Exception:
            # Catch unexpected errors safely without exposing local vars
            safe_message = "Unexpected error occurred during Telegram send."
            return TelegramSendResult(
                success=False, status_code=None, error_type="UNEXPECTED_ERROR",
                message=safe_message, retry_after=None
            )
