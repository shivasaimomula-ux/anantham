import { siteOrigin } from '#lib/seo/origin';
import type { RequestHandler } from './$types';

// Pages are open to crawlers; the JSON API endpoints are not content and are kept out.
export const GET: RequestHandler = ({ url }) => {
	const origin = siteOrigin(url.origin);
	const body = `User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: ${origin}/sitemap.xml\n`;
	return new Response(body, {
		headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'public, max-age=3600' }
	});
};
