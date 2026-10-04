from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest
from getyoutubetranscript import GetYouTubeTranscriptError

from crewai_getyoutubetranscript import GetYouTubeTranscriptTool, YouTubeChannelVideosTool, YouTubeSearchTool

RESULT = {
    "video_id": "jNQXAC9IVRw",
    "language_code": "en",
    "title": "Me at the zoo",
    "author_name": "jawed",
    "transcript": "All right, so here we are",
    "segments": [{"start": 61.0, "duration": 2.0, "text": "All right, so here we are"}],
}


def _tool(cls, client):
    tool = cls(api_key="test-key")
    tool._client = client
    return tool


def test_transcript_plain_and_timed():
    client = MagicMock()
    client.get_transcript.return_value = RESULT
    tool = _tool(GetYouTubeTranscriptTool, client)
    assert tool.run(video="jNQXAC9IVRw").endswith("\n\nAll right, so here we are")
    assert tool.run(video="jNQXAC9IVRw", timestamps=True).endswith("\n\n[1:01] All right, so here we are")
    assert client.get_transcript.call_args.kwargs == {"language": None, "timestamps": True}


def test_api_errors_are_returned_as_text():
    client = MagicMock()
    client.get_transcript.side_effect = GetYouTubeTranscriptError(
        "INVALID_URL", "Not a recognizable YouTube video URL or id.", 400
    )
    assert (
        _tool(GetYouTubeTranscriptTool, client).run(video="x") == "Error: Not a recognizable YouTube video URL or id."
    )


def test_search_passes_args_and_returns_json():
    client = MagicMock()
    client.search.return_value = {"video_results": [], "continuation_token": "t"}
    out = _tool(YouTubeSearchTool, client).run(query="q", type="channel", page_token="p")
    client.search.assert_called_once_with("q", type="channel", page_token="p")
    assert json.loads(out)["continuation_token"] == "t"


def test_channel_videos_token_only_and_missing_both():
    client = MagicMock()
    client.list_channel_videos.return_value = {"videos": [], "has_more": False}
    tool = _tool(YouTubeChannelVideosTool, client)
    tool.run(continuation="tok")
    client.list_channel_videos.assert_called_once_with(channel=None, continuation="tok")
    assert tool.run().startswith("Error: give a channel")


def test_env_var_declared_and_missing_key_message(monkeypatch):
    assert [v.name for v in GetYouTubeTranscriptTool().env_vars] == ["GETYOUTUBETRANSCRIPT_API_KEY"]
    monkeypatch.delenv("GETYOUTUBETRANSCRIPT_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GETYOUTUBETRANSCRIPT_API_KEY"):
        _ = GetYouTubeTranscriptTool().client


def test_key_from_env(monkeypatch):
    monkeypatch.setenv("GETYOUTUBETRANSCRIPT_API_KEY", "env-key")
    assert GetYouTubeTranscriptTool().client.api_key == "env-key"
