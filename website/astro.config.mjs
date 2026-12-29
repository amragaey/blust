import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { readFileSync } from 'node:fs';

// SITE_URL and SITE_BASE override the address (generate.py reads SITE_BASE too).
const site = process.env.SITE_URL ?? 'https://blust.dev';
const base = (process.env.SITE_BASE ?? '').replace(/\/$/, '');
const blood = JSON.parse(readFileSync(new URL('./blood.tmLanguage.json', import.meta.url), 'utf8'));
const group = (label, directory) => ({ label, items: [{ autogenerate: { directory } }] });

export default defineConfig({
  site,
  base: base || '/',
  trailingSlash: 'always',
  integrations: [
    starlight({
      title: 'Blust',
      description: 'Blust is a fast, Express-style web framework for the Blood language (bloodlang): routing, middleware, OpenAPI and optional cells.',
      logo: { light: './src/assets/logo-light.svg', dark: './src/assets/logo-dark.svg', alt: 'Blust logo', replacesTitle: true },
      favicon: '/favicon.svg',
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/amragaey/blust' }],
      components: { SocialIcons: './src/components/SocialIcons.astro' },
      customCss: ['@fontsource/space-grotesk/500.css', '@fontsource/space-grotesk/700.css', './src/styles/custom.css'],
      // Long lines wrap, so no signature or dependency line is cut off at the edge.
      expressiveCode: { shiki: { langs: [blood] }, defaultProps: { wrap: true, hangingIndent: 2 } },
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
