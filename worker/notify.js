// Emails Cameron when someone submits a form on the site, via Resend.
// Needs secrets RESEND_API_KEY and NOTIFY_TO (where to send). Does nothing if either is missing.
const LABEL = {
  'verified-list': 'Verified list sign-up', signup: 'Strikethrough Pro enquiry',
  'check-request': 'Check request', watch: 'Price-drop alert set',
};
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function notifyMessage(rec) {
  const label = LABEL[rec.form] || rec.form;
  const who = rec.email || rec.e || 'no email given';
  const what = rec.query || rec.deal || rec.d || '';
  const subject = `${label}: ${who}${what ? ' · ' + String(what).slice(0, 60) : ''}`;
  const rows = Object.entries(rec).filter(([k, v]) => v !== '' && v != null && k !== 't');
  const text = `${label}\n\n` + rows.map(([k, v]) => `${k}: ${v}`).join('\n') +
    `\n\nAll submissions: https://strikethrough.com.au/api/export?key=<your export key>`;
  const html = `<div style="font:14px/1.5 -apple-system,Segoe UI,sans-serif"><p style="font-size:16px;font-weight:700;margin:0 0 10px">${esc(label)}</p>` +
    `<table style="border-collapse:collapse">${rows.map(([k, v]) => `<tr><td style="padding:3px 12px 3px 0;color:#666">${esc(k)}</td><td style="padding:3px 0">${esc(v)}</td></tr>`).join('')}</table>` +
    `<p style="color:#888;font-size:12px;margin-top:16px">Sent by strikethrough.com.au when a form is submitted.</p></div>`;
  return { subject, text, html };
}

export async function notify(env, rec, fetchImpl = fetch) {
  if (!env.RESEND_API_KEY || !env.NOTIFY_TO) return { sent: false, why: 'not configured' };
  const m = notifyMessage(rec);
  const replyTo = rec.email || rec.e;
  const r = await fetchImpl('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.ALERT_FROM || 'Strikethrough <alerts@strikethrough.com.au>',
      to: String(env.NOTIFY_TO).split(',').map((s) => s.trim()).filter(Boolean),
      subject: m.subject, text: m.text, html: m.html,
      ...(replyTo ? { reply_to: replyTo } : {}),
    }),
  });
  return { sent: r.ok, status: r.status, detail: r.ok ? '' : (await r.text()).slice(0, 300) };
}
