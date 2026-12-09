// @ts-check
import { defineConfig } from 'astro/config';

export default defineConfig({
  // Il sito pubblico vive sul dominio; lo studio privato (noindex) resta sull'indirizzo workers.dev
  site: process.env.EDIZIONE === 'pubblica' ? 'https://dreamspaceltd.com' : 'https://dreamspace-sito.mkbado.workers.dev',
  trailingSlash: 'always',
  build: { format: 'directory' },
});
