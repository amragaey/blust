import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { readFileSync } from 'node:fs';

// For blust.dev: SITE_URL=https://blust.dev SITE_BASE=/ (generate.py reads SITE_BASE too).
const site = process.env.SITE_URL ?? 'https://amragaey.github.io';
const base = (process.env.SITE_BASE ?? '/blust').replace(/\/$/, '');
const blood = JSON.parse(readFileSync(new URL('./blood.tmLanguage.json', import.meta.url), 'utf8'));
const group = (label, directory) => ({ label, items: [{ autogenerate: { directory } }] });

export default defineConfig({
  site,
  base: base || '/',
  trailingSlash: 'always',
  integrations: [
    starlight({
      title: 'Blust',
      description: 'A tiny Express-style web framework for Blood.',
      logo: { light: './src/assets/logo-light.svg', dark: './src/assets/logo-dark.svg', replacesTitle: true },
      favicon: '/favicon.svg',
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/amragaey/blust' }],
      customCss: ['@fontsource/space-grotesk/500.css', '@fontsource/space-grotesk/700.css', './src/styles/custom.css'],
      expressiveCode: { shiki: { langs: [blood] } },
      head: [
        { tag: 'meta', attrs: { property: 'og:image', content: `${site}${base}/og.png` } },
        { tag: 'meta', attrs: { name: 'twitter:card', content: 'summary_large_image' } },
      ],
      sidebar: [
        group('Start', 'start'),
        group('Guide', 'guide'),
        group('Cells', 'cells'),
        group('Recipes', 'recipes'),
        group('Production', 'production'),
        group('API reference', 'reference'),
        group('Examples', 'examples'),
        group('Project', 'project'),
      ],
    }),
  ],
});
