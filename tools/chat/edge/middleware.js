// Marejada · mete el chat automático en una web ya publicada sin tocar su HTML.
export const config = { matcher: ['/'] };

export default async function middleware(request) {
  const res = await fetch(new URL('/index.html', request.url), { headers: { 'x-mjc': '1' } });
  if (!res.ok) return;
  let html = await res.text();
  if (!html.includes('chat-auto.js') && !html.includes('MAREJADA_CHAT')) {
    html = html.replace(/<\/body>/i, '<script src="https://marejada-chat.vercel.app/chat-auto.js" defer></script></body>');
  }
  return new Response(html, {
    status: 200,
    headers: { 'content-type': 'text/html; charset=utf-8', 'x-robots-tag': 'noindex, nofollow', 'cache-control': 'public, max-age=0, must-revalidate' }
  });
}
