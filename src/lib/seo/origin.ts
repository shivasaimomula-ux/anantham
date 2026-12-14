import { env } from '$env/dynamic/public';

/**
 * The canonical origin for absolute URLs (canonical, Open Graph, sitemap).
 * Set PUBLIC_SITE_URL (e.g. https://herbenzo.com) in Vercel once the custom domain
 * is live, so the vercel.app preview never competes with it in search. Falls back
 * to the origin the request came in on.
 */
export function siteOrigin(requestOrigin: string): string {
	const configured = env.PUBLIC_SITE_URL?.trim();
	return (configured || requestOrigin).replace(/\/+$/, '');
}
