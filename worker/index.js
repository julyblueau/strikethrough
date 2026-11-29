// Cloudflare Worker entry. Static files are served straight from the assets
// (see wrangler.jsonc); only /api/* requests reach this code, plus the scheduled alert job.
import { onRequestPost as subscribe, onRequestGet as subscribeGet } from './api/subscribe.js';
import { onRequestGet as exportCsv } from './api/export.js';
import { onRequestGet as unwatch } from './api/unwatch.js';
import { onRequestGet as resolve } from './api/resolve.js';
import { runAlerts } from './alerts.js';
import { notify } from './notify.js';

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    const c = { request, env, ctx };
    if (pathname === '/api/subscribe') return request.method === 'POST' ? subscribe(c) : subscribeGet(c);
    if (pathname === '/api/export' && request.method === 'GET') return exportCsv(c);
    if (pathname === '/api/unwatch' && (request.method === 'GET' || request.method === 'POST')) return unwatch(c);
    if (pathname === '/api/resolve' && request.method === 'GET') return resolve(c);
    if (pathname === '/api/test-email' && request.method === 'GET') {
      // Sends one test notification so you can check the Resend setup. Same key as the export.
      const key = new URL(request.url).searchParams.get('key') || '';
      if (!env.EXPORT_KEY || env.EXPORT_KEY.length < 16 || key !== env.EXPORT_KEY) return new Response('Not found', { status: 404 });
      const r = await notify(env, { form: 'test', email: '', note: 'Test from /api/test-email. If you can read this, form notifications work.', ts: new Date().toISOString() });
      return new Response(JSON.stringify(r), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
    }
    if (pathname.startsWith('/api/')) return new Response('Not found', { status: 404 });
    return env.ASSETS.fetch(request);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(runAlerts(env).then((r) => console.log('alerts', JSON.stringify(r))));
  },
};
