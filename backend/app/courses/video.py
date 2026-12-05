import re
from typing import Annotated

from pydantic import HttpUrl, StringConstraints, ValidatorFunctionWrapHandler, WrapValidator

NATIVE_VIDEO_HOSTS = {"upload.wikimedia.org", "video.fosdem.org"}
YOUTUBE_WATCH_PREFIX = "https://www.youtube.com/watch?v="
YOUTUBE_ID_PATTERN = r"[A-Za-z0-9_-]{11}"
YouTubeId = Annotated[
    str, StringConstraints(min_length=11, max_length=11, pattern=YOUTUBE_ID_PATTERN)
]


def validate_video_url(value: object, handler: ValidatorFunctionWrapHandler) -> HttpUrl:
    if isinstance(value, str) and any(
        char.isspace() or ord(char) < 32 or char in "\\<>" for char in value
    ):
        raise ValueError("Use a credential-free HTTP or HTTPS video URL")
    parsed: HttpUrl = handler(value)
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Use a credential-free HTTP or HTTPS video URL")
    host = (parsed.host or "").rstrip(".")
    if host == "youtu.be" or any(
        host == domain or host.endswith(f".{domain}")
        for domain in ("youtube.com", "youtube-nocookie.com")
    ):
        if not re.fullmatch(re.escape(YOUTUBE_WATCH_PREFIX) + YOUTUBE_ID_PATTERN, str(value)):
            raise ValueError("Use a YouTube watch URL with an 11-character video ID")
    return parsed


LessonVideoUrl = Annotated[HttpUrl, WrapValidator(validate_video_url)]
