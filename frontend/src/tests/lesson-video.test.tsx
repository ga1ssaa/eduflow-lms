import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { LessonVideo } from '../components/LessonVideo';

const source = 'https://upload.wikimedia.org/test-educational-video.webm';
const youtubeId = '-0uVBtXCZ_s';
const watch = `https://www.youtube.com/watch?v=${youtubeId}`;

describe('lesson video media', () => {
  it('does not add a video region when a lesson has no video', () => {
    const { container } = render(
      <LessonVideo url={null} title="Text lesson" />,
    );
    expect(container).toBeEmptyDOMElement();
  });

  it('provides native playback controls without autoplay or completion coupling', () => {
    render(<LessonVideo url={source} title="Web foundations" />);
    const video = screen.getByLabelText('Lesson video: Web foundations');
    expect(video).toHaveAttribute('controls');
    expect(video).toHaveAttribute('playsinline');
    expect(video).toHaveAttribute('preload', 'metadata');
    expect(video).not.toHaveAttribute('autoplay');
    expect(screen.getByRole('status')).toHaveTextContent('Loading video');
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
    fireEvent.loadedMetadata(video);
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
    fireEvent.ended(video);
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
  });

  it('offers a safe source link after a load failure and never blocks text learning', () => {
    render(<LessonVideo url={source} title="Lesson" />);
    fireEvent.error(screen.getByLabelText('Lesson video: Lesson'));
    expect(screen.getByRole('status')).toHaveTextContent('could not load');
    expect(screen.getByRole('link')).toHaveAttribute('href', source);
    expect(screen.getByRole('link')).toHaveAttribute(
      'rel',
      'noopener noreferrer',
    );
  });

  it('preserves external provider links instead of attempting unsafe embeds', () => {
    render(
      <LessonVideo url="https://example.test/watch?v=lesson" title="Lesson" />,
    );
    expect(screen.queryByLabelText(/Lesson video:/)).not.toBeInTheDocument();
    expect(screen.getByRole('link')).toHaveAttribute(
      'href',
      'https://example.test/watch?v=lesson',
    );
  });

  it('keeps unapproved direct media as an external link', () => {
    const { container } = render(
      <LessonVideo url="https://example.test/file.webm" title="Lesson" />,
    );
    expect(container.querySelector('iframe, video')).toBeNull();
    expect(screen.getByRole('link')).toHaveAttribute(
      'href',
      'https://example.test/file.webm',
    );
  });

  it('renders the official privacy-enhanced player immediately with autoplay disabled', () => {
    render(<LessonVideo url={watch} title="SQL" />);
    const player = screen.getByTitle('YouTube video: SQL');
    expect(player).toHaveAttribute(
      'src',
      `https://www.youtube-nocookie.com/embed/${youtubeId}`,
    );
    expect(player).toHaveAttribute(
      'referrerpolicy',
      'strict-origin-when-cross-origin',
    );
    expect(player).toHaveAttribute('allowfullscreen');
    expect(player.getAttribute('allow')).not.toContain('autoplay');
    expect(player.nextElementSibling).toHaveTextContent(
      'YouTube receives connection data when this player loads.',
    );
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
  });

  it('renders the new player when navigating to another YouTube video', () => {
    const view = render(<LessonVideo url={watch} title="SQL" />);
    view.rerender(
      <LessonVideo
        url="https://www.youtube.com/watch?v=yf95LLCbmLs"
        title="Python"
      />,
    );
    expect(screen.queryByTitle('YouTube video: SQL')).not.toBeInTheDocument();
    expect(screen.getByTitle('YouTube video: Python')).toHaveAttribute(
      'src',
      'https://www.youtube-nocookie.com/embed/yf95LLCbmLs',
    );
  });

  it.each([
    'javascript:alert(1)',
    'data:video/mp4;base64,AA',
    'invalid',
    'https://user:secret@example.test/lesson.mp4',
    `${watch}&autoplay=1`,
    `${watch}#fragment`,
    'https://www.youtube.com/watch?v=../../oops',
    'https://www.youtube-nocookie.com/embed/yf95LLCbmLs',
    'https://youtu.be/yf95LLCbmLs',
    'https://www.youtube%2ecom/watch?v=yf95LLCbmLs',
    '<iframe src="https://example.test"></iframe>',
  ])('rejects unsupported or credential-bearing media: %s', (url) => {
    render(<LessonVideo url={url} title="Lesson" />);
    expect(screen.getByRole('status')).toHaveTextContent('not supported');
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
  });

  it('resets the loading/error state when navigating to a different video', () => {
    const view = render(<LessonVideo url={source} title="First" />);
    fireEvent.error(screen.getByLabelText('Lesson video: First'));
    view.rerender(
      <LessonVideo url="https://video.fosdem.org/second.mp4" title="Second" />,
    );
    expect(screen.getByRole('status')).toHaveTextContent('Loading video');
  });
});
