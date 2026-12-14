import { PAGES, abs } from '#lib/seo/site';
import { siteOrigin } from '#lib/seo/origin';
import type { RequestHandler } from './$types';

export const GET: RequestHandler = ({ url }) => {
	const origin = siteOrigin(url.origin);
	const urls = Object.entries(PAGES)
		.map(
			([path, m]) =>
				`  <url>\n    <loc>${abs(origin, path)}</loc>\n` +
				(m.changefreq ? `    <changefreq>${m.changefreq}</changefreq>\n` : '') +
				(m.priority != null ? `    <priority>${m.priority.toFixed(1)}</priority>\n` : '') +
				`  </url>`
		)
		.join('\n');
	const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`;
	return new Response(xml, {
		headers: {
			'Content-Type': 'application/xml; charset=utf-8',
			'Cache-Control': 'public, max-age=3600'
		}
	});
};
