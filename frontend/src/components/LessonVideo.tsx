import { useState } from 'react';
import { ExternalLink } from 'lucide-react';
import { safeVideo } from './ui';
import './lesson-video.css';

const nativeHosts = new Set(['upload.wikimedia.org', 'video.fosdem.org']);
const youtubeWatch =
  /^https:\/\/www\.youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})$/;

export function LessonVideo({
  url,
  title,
}: {
  url: string | null;
  title: string;
}) {
  if (!url) return null;
  const source = safeVideo(url);
  const videoId = source && youtubeWatch.exec(url)?.[1];
  if (videoId)
    return <YouTubeVideo key={videoId} videoId={videoId} title={title} />;
  const parsed = source ? new URL(source) : null;
  if (
    !source ||
    !parsed ||
    /(^|\.)(youtube\.com|youtu\.be|youtube-nocookie\.com)\.?$/.test(
      parsed.hostname,
    )
  ) {
    return <p role="status">This lesson’s video URL is not supported.</p>;
  }
  const direct =
    parsed.protocol === 'https:' &&
    nativeHosts.has(parsed.host) &&
    !source.includes('?') &&
    !source.includes('#') &&
    /\.(mp4|webm|ogv)$/i.test(parsed.pathname);
  return direct ? (
    <VideoMedia key={source} source={source} title={title} />
  ) : (
    <SourceLink source={source} />
  );
}

function SourceLink({ source }: { source: string }) {
  return (
    <a
      className="video-link"
      href={source}
      target="_blank"
      rel="noopener noreferrer"
    >
      Open lesson video <ExternalLink size={18} aria-hidden="true" />
      <span className="sr-only">(opens in a new tab)</span>
    </a>
  );
}

function YouTubeVideo({ videoId, title }: { videoId: string; title: string }) {
  return (
    <div className="lesson-video">
      <iframe
        src={`https://www.youtube-nocookie.com/embed/${videoId}`}
        title={`YouTube video: ${title}`}
        referrerPolicy="strict-origin-when-cross-origin"
        allow="encrypted-media; picture-in-picture; fullscreen"
        allowFullScreen
      />
      <p className="small muted">
        YouTube receives connection data when this player loads.
      </p>
    </div>
  );
}

function VideoMedia({ source, title }: { source: string; title: string }) {
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  return (
    <div className="lesson-video">
      <video
        aria-label={`Lesson video: ${title}`}
        controls
        playsInline
        preload="metadata"
        src={source}
        onLoadedMetadata={() => setState('ready')}
        onError={() => setState('error')}
      >
        Your browser does not support this video format.
      </video>
      {state !== 'ready' && (
        <p className="small muted" role="status">
          {state === 'loading'
            ? 'Loading video… You can keep reading below.'
            : 'The video could not load. You can open the source or continue with the lesson text.'}
        </p>
      )}
      {state === 'error' && <SourceLink source={source} />}
    </div>
  );
}
