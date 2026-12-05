import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { describe, expect, it } from 'vitest';

const template = JSON.parse(readFileSync('vercel.json.example', 'utf8'));
const production = JSON.parse(readFileSync('vercel.json', 'utf8'));

describe.each([
  ['template', template, 'replace-with-render-host.invalid'],
  ['production', production, 'eduflow-api-og4r.onrender.com'],
])('Vercel %s deployment configuration', (_name, config, hostname) => {
  const rule = config.headers.find((item: { source: string }) =>
    new RegExp(`^${item.source}$`).test('/login'),
  );
  const headers = new Map<string, string>(
    rule.headers.map(({ key, value }: { key: string; value: string }) => [
      key,
      value,
    ]),
  );
  const directives = new Map(
    headers
      .get('Content-Security-Policy')!
      .split(';')
      .map((directive) => {
        const [name, ...sources] = directive.trim().split(/\s+/);
        return [name, sources] as const;
      }),
  );
  it('proxies the unchanged API prefix before the SPA fallback', () => {
    expect(config.rewrites[0]).toEqual({
      source: '/api/v1/:path*',
      destination: `https://${hostname}/api/v1/:path*`,
    });
    const fallback = new RegExp(`^${config.rewrites[1].source}$`);
    for (const path of ['/login', '/learning', '/courses/python']) {
      expect(fallback.test(path)).toBe(true);
    }
    for (const path of ['/api', '/api/v1/health', '/api/unknown']) {
      expect(fallback.test(path)).toBe(false);
    }
    expect(config.rewrites[1].destination).toBe('/index.html');
  });

  it('disables proxy caching, including authenticated responses', () => {
    expect(config.headers).toContainEqual({
      source: '/api/v1/:path*',
      headers: [
        { key: 'Cache-Control', value: 'no-store' },
        { key: 'CDN-Cache-Control', value: 'no-store' },
        { key: 'Vercel-CDN-Cache-Control', value: 'no-store' },
        { key: 'x-vercel-enable-rewrite-caching', value: '0' },
      ],
    });
  });

  it('restricts scripts while allowing the approved theme bootstrap', () => {
    const bootstrap = readFileSync('index.html', 'utf8').match(
      /<script>([\s\S]*?)<\/script>/,
    )?.[1];
    expect(bootstrap).toBeDefined();
    const hash = createHash('sha256').update(bootstrap!).digest('base64');
    expect(headers.get('Content-Security-Policy')).toContain(
      `script-src 'self' 'sha256-${hash}'`,
    );
    expect(headers.get('Content-Security-Policy')).toContain(
      "frame-ancestors 'none'",
    );
    expect(headers.get('Strict-Transport-Security')).toBe('max-age=31536000');
  });
  it('allows only the approved privacy-enhanced YouTube frame origin', () => {
    expect(directives.get('frame-src')).toEqual([
      'https://www.youtube-nocookie.com',
    ]);
    expect(directives.get('frame-ancestors')).toEqual(["'none'"]);
  });

  it.each([
    'https://www.youtube.com/embed/aqz-KE-bpKQ',
    'https://youtube-nocookie.com/embed/aqz-KE-bpKQ',
    'http://www.youtube-nocookie.com/embed/aqz-KE-bpKQ',
    'https://www.youtube-nocookie.com.unapproved.example/embed/aqz-KE-bpKQ',
    'https://unapproved.example/embed/aqz-KE-bpKQ',
  ])('rejects the unapproved frame origin in %s', (url) => {
    expect(directives.get('frame-src')).not.toContain(new URL(url).origin);
  });

  it('supports bundled assets, same-origin API calls and HTTPS native videos', () => {
    expect(directives.get('default-src')).toEqual(["'self'"]);
    expect(directives.get('img-src')).toEqual(["'self'", 'data:']);
    expect(directives.get('font-src')).toEqual(["'self'"]);
    expect(directives.get('style-src')).toEqual(["'self'", "'unsafe-inline'"]);
    expect(directives.get('media-src')).toEqual(["'self'", 'https:']);
    expect(directives.get('connect-src')).toEqual(["'self'"]);
    expect(directives.get('object-src')).toEqual(["'none'"]);
    expect(directives.get('base-uri')).toEqual(["'none'"]);
    expect(directives.get('form-action')).toEqual(["'self'"]);
  });
});

it('changes only the upstream hostname from the reviewed template', () => {
  expect(production).toEqual({
    ...template,
    rewrites: [
      {
        ...template.rewrites[0],
        destination: 'https://eduflow-api-og4r.onrender.com/api/v1/:path*',
      },
      ...template.rewrites.slice(1),
    ],
  });
});
