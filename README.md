# crewai-getyoutubetranscript

YouTube transcript tools for [CrewAI](https://www.crewai.com) agents, powered by the [GetYouTubeTranscript](https://getyoutubetranscript.com) API. Let your crew read any YouTube video's transcript (optionally with `[m:ss]` timestamps), search YouTube, and list a channel's videos.

The API fetches transcripts on its own servers, so it works from cloud servers without proxies, and without `RequestBlocked` / `IpBlocked` errors.

Setup guide with examples: [YouTube transcripts in CrewAI](https://getyoutubetranscript.com/integrations/crewai). Package: [PyPI](https://pypi.org/project/crewai-getyoutubetranscript/).

## Install

```bash
pip install crewai-getyoutubetranscript
```

Get an API key at [getyoutubetranscript.com/dashboard](https://getyoutubetranscript.com/dashboard) (see [pricing](https://getyoutubetranscript.com/pricing) for plans and credits):

```bash
export GETYOUTUBETRANSCRIPT_API_KEY=sk_live_...
```

Or pass `api_key="..."` to any tool.

## Tools

| Class | What it does |
| --- | --- |
| `GetYouTubeTranscriptTool` | Transcript of a video (URL or ID) with title and channel. `timestamps=True` gives `[m:ss]` lines. |
| `YouTubeSearchTool` | Search YouTube for videos or channels. JSON with a `continuation_token` for the next page. |
| `YouTubeChannelVideosTool` | A channel's videos (by @handle, URL or ID), newest first, page by page. |

API errors (no captions, invalid video, out of credits) come back to the agent as `Error: ...` text instead of raising.

## Example

```python
from crewai import Agent, Crew, Task
from crewai_getyoutubetranscript import GetYouTubeTranscriptTool, YouTubeSearchTool

researcher = Agent(
    role="Video researcher",
    goal="Find the best YouTube talks on a topic and summarize them with timestamps",
    backstory="You turn long videos into short, cited notes.",
    tools=[YouTubeSearchTool(), GetYouTubeTranscriptTool()],
)

task = Task(
    description="Find a talk about vector databases and summarize its key points with [m:ss] timestamps.",
    expected_output="A bullet list of key points, each with a timestamp.",
    agent=researcher,
)

print(Crew(agents=[researcher], tasks=[task]).kickoff())
```

Use a tool directly:

```python
print(GetYouTubeTranscriptTool().run(video="https://youtu.be/jNQXAC9IVRw", timestamps=True))
```

## Pricing

Each transcript, search or channel page uses one credit from your GetYouTubeTranscript account. Failed requests are not charged.

## Links

- [GetYouTubeTranscript API docs](https://getyoutubetranscript.com/docs)
- [Python SDK](https://pypi.org/project/getyoutubetranscript/) (this package is built on it)
- [License: MIT](LICENSE)
