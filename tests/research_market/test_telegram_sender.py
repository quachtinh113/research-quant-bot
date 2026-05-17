import os
import json
import urllib.error
from unittest.mock import patch, MagicMock
from src.research_market.telegram_sender import TelegramSender, TelegramSendResult

def test_successful_send_returns_success(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_response = MagicMock()
        mock_response.getcode.return_value = 200
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        sender = TelegramSender()
        html_msg = "<b>Success</b>"
        result = sender.send(html_msg)
        
        assert result.success is True
        assert result.status_code == 200
        
        # Verify payload preserves the original HTML message body
        req = mock_urlopen.call_args[0][0]
        payload = json.loads(req.data.decode("utf-8"))
        assert payload["text"] == html_msg
        assert payload["parse_mode"] == "HTML"

def test_missing_token_returns_false_and_does_not_call_network(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        sender = TelegramSender()
        result = sender.send("<b>Hello</b>")
        
        assert result.success is False
        assert result.error_type == "MISSING_ENV"
        assert "TELEGRAM_BOT_TOKEN" in result.message
        mock_urlopen.assert_not_called()

def test_missing_chat_id_returns_false_and_does_not_call_network(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        sender = TelegramSender()
        result = sender.send("<b>Hello</b>")
        
        assert result.success is False
        assert result.error_type == "MISSING_ENV"
        assert "TELEGRAM_CHAT_ID" in result.message
        mock_urlopen.assert_not_called()

def test_400_bad_request_handled_safely(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = urllib.error.HTTPError(
            "http://mock", 400, "Bad Request", {}, None
        )
        
        sender = TelegramSender()
        result = sender.send("<b>Bad format</b>")
        
        assert result.success is False
        assert result.status_code == 400
        assert result.error_type == "HTTP_400"
        # Token is never included in returned error message
        assert "mock_token" not in result.message

def test_401_unauthorized_handled_safely(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = urllib.error.HTTPError(
            "http://mock", 401, "Unauthorized", {}, None
        )
        
        sender = TelegramSender()
        result = sender.send("<b>Test</b>")
        
        assert result.success is False
        assert result.status_code == 401
        assert result.error_type == "HTTP_401"
        assert "mock_token" not in result.message

def test_429_too_many_requests_extracts_retry_after(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        headers = MagicMock()
        headers.get.return_value = "45"
        mock_urlopen.side_effect = urllib.error.HTTPError(
            "http://mock", 429, "Too Many Requests", headers, None
        )
        
        sender = TelegramSender()
        result = sender.send("<b>Spam</b>")
        
        assert result.success is False
        assert result.status_code == 429
        assert result.error_type == "HTTP_429"
        assert result.retry_after == 45
        assert "mock_token" not in result.message

def test_network_timeout_handled_safely(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        import socket
        mock_urlopen.side_effect = urllib.error.URLError(socket.timeout("timeout"))
        
        sender = TelegramSender()
        result = sender.send("<b>Timeout</b>")
        
        assert result.success is False
        assert result.error_type == "NETWORK_ERROR"
        assert "mock_token" not in result.message

def test_unexpected_exception_handled_safely(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "mock_token_secret_123")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    
    with patch("urllib.request.urlopen") as mock_urlopen:
        # Simulate a generic error that might accidentally contain the token string
        mock_urlopen.side_effect = Exception("System error near mock_token_secret_123")
        
        sender = TelegramSender()
        result = sender.send("<b>Error</b>")
        
        assert result.success is False
        assert result.error_type == "UNEXPECTED_ERROR"
        # The result message must strictly NOT contain the token, even if the raw exception did
        assert "mock_token_secret_123" not in result.message
