"""CrewAI tools for the GetYouTubeTranscript API: YouTube transcripts, search and channel videos."""

from __future__ import annotations

import json
import os
from typing import Any, Literal

from crewai.tools import BaseTool, EnvVar
from getyoutubetranscript import Client, GetYouTubeTranscriptError, to_timed_text
from pydantic import BaseModel, Field, PrivateAttr

API_KEY_ENV = "GETYOUTUBETRANSCRIPT_API_KEY"
_ENV_VARS = [
    EnvVar(
        name=API_KEY_ENV,
        description="GetYouTubeTranscript API key, from https://getyoutubetranscript.com/dashboard",
        required=True,
    )
]


class _GetYouTubeTranscriptBase(BaseTool):
    api_key: str | None = Field(default=None, description="API key. Defaults to GETYOUTUBETRANSCRIPT_API_KEY.")
    env_vars: list[EnvVar] = _ENV_VARS
    _client: Client | None = PrivateAttr(default=None)

    @property
    def client(self) -> Client:
        if self._client is None:
            key = self.api_key or os.environ.get(API_KEY_ENV)
            if not key:
                raise ValueError(
                    f"A GetYouTubeTranscript API key is required. Pass api_key=... or set {API_KEY_ENV}. "
                    "Get one at https://getyoutubetranscript.com/dashboard"
                )
            self._client = Client(api_key=key)
        return self._client


class TranscriptInput(BaseModel):
    video: str = Field(description="YouTube video URL (watch, youtu.be, Shorts or live) or the 11-character video ID.")
    language: str | None = Field(default=None, description="Optional caption language code, e.g. 'en' or 'es'.")
    timestamps: bool = Field(
        default=False, description="True to prefix each caption line with its start time, e.g. [1:05]."
    )


class GetYouTubeTranscriptTool(_GetYouTubeTranscriptBase):
    """Get the transcript of a YouTube video, with title and channel."""

    name: str = "YouTube Transcript"
    description: str = (
        "Get the transcript (spoken text) of a YouTube video from its URL or video ID, with the title and channel. "
        "Set timestamps to true for [m:ss] lines you can quote or link."
    )
    args_schema: type[BaseModel] = TranscriptInput

    def _run(self, video: str, language: str | None = None, timestamps: bool = False, **kwargs: Any) -> str:
        try:
            result = self.client.get_transcript(video, language=language, timestamps=timestamps)
        except GetYouTubeTranscriptError as e:
            return f"Error: {e.message}"
        body = to_timed_text(result) if timestamps and result.get("segments") else result.get("transcript", "")
        return (
            f"Title: {result.get('title', '')}\nChannel: {result.get('author_name', '')}\n"
            f"Language: {result.get('language_code', '')}\n\n{body}"
        )


class SearchInput(BaseModel):
    query: str = Field(description="What to search YouTube for.")
    type: Literal["video", "channel"] = Field(default="video", description="Search for videos or channels.")
    page_token: str | None = Field(
        default=None, description="continuation_token from a previous search, for the next page."
    )


class YouTubeSearchTool(_GetYouTubeTranscriptBase):
    """Search YouTube for videos or channels."""

    name: str = "YouTube Search"
    description: str = (
        "Search YouTube for videos or channels. Returns JSON with titles, video or channel IDs, links, channel, "
        "views, length and upload date, plus a continuation_token for the next page."
    )
    args_schema: type[BaseModel] = SearchInput

    def _run(self, query: str, type: str = "video", page_token: str | None = None, **kwargs: Any) -> str:
        try:
            return json.dumps(self.client.search(query, type=type, page_token=page_token), ensure_ascii=False)
        except GetYouTubeTranscriptError as e:
            return f"Error: {e.message}"


class ChannelVideosInput(BaseModel):
    channel: str | None = Field(
        default=None, description="Channel @handle, URL or UC... ID. Required unless continuation is given."
    )
    continuation: str | None = Field(
        default=None, description="continuation_token from a previous response, for the next page."
    )


class YouTubeChannelVideosTool(_GetYouTubeTranscriptBase):
    """List a YouTube channel's videos, newest first."""

    name: str = "YouTube Channel Videos"
    description: str = (
        "List a YouTube channel's videos, newest first, one page at a time. Pass the previous continuation_token "
        "as continuation for the next page. Useful before getting transcripts for a whole channel."
    )
    args_schema: type[BaseModel] = ChannelVideosInput

    def _run(self, channel: str | None = None, continuation: str | None = None, **kwargs: Any) -> str:
        if not channel and not continuation:
            return "Error: give a channel for the first page, or a continuation token for later pages."
        try:
            result = self.client.list_channel_videos(
                channel=None if continuation else channel, continuation=continuation
            )
        except GetYouTubeTranscriptError as e:
            return f"Error: {e.message}"
        return json.dumps(result, ensure_ascii=False)
