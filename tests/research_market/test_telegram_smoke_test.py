import os
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
from scripts.run_telegram_smoke_test import run_smoke_test

@pytest.fixture(autouse=True)
def clean_env():
    # Store original env
    original_env = dict(os.environ)
    # Clear Telegram env vars to prevent accidental real tests
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ.pop("TELEGRAM_CHAT_ID", None)
    yield
    # Restore original env
    os.environ.clear()
    os.environ.update(original_env)

@patch("scripts.run_telegram_smoke_test.TelegramSender")
@patch("scripts.run_telegram_smoke_test.safe_load_env")
def test_smoke_test_success(mock_load_env, mock_sender_class, capsys):
    mock_load_env.side_effect = lambda: os.environ.update({
        "TELEGRAM_BOT_TOKEN": "dummy_token",
        "TELEGRAM_CHAT_ID": "dummy_chat_id"
    })
    
    mock_instance = MagicMock()
    mock_instance.send.return_value = MagicMock(success=True, error_type=None, message="Success")
    mock_sender_class.return_value = mock_instance
    
    run_smoke_test([])
    
    mock_instance.send.assert_called_once()
    args, _ = mock_instance.send.call_args
    assert "XAUUSD" in args[0]
    
    captured = capsys.readouterr()
    assert "🎉 Smoke test passed!" in captured.out
    assert "dummy_token" not in captured.out
    assert "dummy_token" not in captured.err

@patch("scripts.run_telegram_smoke_test.TelegramSender")
def test_smoke_test_dry_run(mock_sender_class, capsys):
    run_smoke_test(["--dry-run"])
    mock_sender_class.assert_not_called()
    
    captured = capsys.readouterr()
    assert "DRY RUN PREVIEW" in captured.out
    assert "MACRO NEWS CONTEXT" in captured.out
    assert "AI MACRO ADVISORY" in captured.out
    assert "Topics:" in captured.out
    assert "Dry run complete. No Telegram message was sent." in captured.out

def test_missing_report_path_fails(capsys):
    with pytest.raises(SystemExit) as e:
        run_smoke_test(["--report-path", "invalid_path.json"])
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "Error: Report file not found" in captured.out

def test_missing_env_fails_when_not_dry_run(capsys):
    with pytest.raises(SystemExit) as e:
        run_smoke_test([])
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set" in captured.out

def test_invalid_json_fails_safely(tmp_path, capsys):
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{bad}")
    
    with pytest.raises(SystemExit) as e:
        run_smoke_test(["--report-path", str(bad_json)])
        
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "Failed to load or validate report" in captured.out

@patch("scripts.run_telegram_smoke_test.TelegramSender")
@patch("scripts.run_telegram_smoke_test.safe_load_env")
def test_smoke_test_failure_response(mock_load_env, mock_sender_class, capsys):
    mock_load_env.side_effect = lambda: os.environ.update({
        "TELEGRAM_BOT_TOKEN": "dummy_token",
        "TELEGRAM_CHAT_ID": "dummy_chat_id"
    })
    
    mock_instance = MagicMock()
    mock_instance.send.return_value = MagicMock(
        success=False, 
        error_type="HTTP_401", 
        message="Unauthorized test",
        retry_after=None
    )
    mock_sender_class.return_value = mock_instance
    
    with pytest.raises(SystemExit) as e:
        run_smoke_test([])
        
    assert e.value.code == 1
    captured = capsys.readouterr()
    assert "❌ Smoke test failed!" in captured.out
    assert "dummy_token" not in captured.out
    assert "dummy_token" not in captured.err
