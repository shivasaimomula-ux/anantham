import { json } from '@sveltejs/kit';
import { getJSON } from '#lib/server/http';
import type { RequestHandler } from './$types';

// Reports whether the app is talking to the ml-service compute host (ADMET_SERVICE_URL)
// or running on its labeled local heuristics. Honest by design: "not configured" is a
// normal mode, not an error — the app works either way.
type Health = { ok?: boolean; rdkit?: boolean; docking?: boolean; tier?: string; version?: string };

export const GET: RequestHandler = async ({ setHeaders }) => {
	// Cache briefly so navigation doesn't hammer the (possibly cold-starting) service.
	setHeaders({ 'cache-control': 'public, max-age=60' });

	const url = process.env.ADMET_SERVICE_URL;
	if (!url) {
		// No service configured — the app uses its labeled heuristics. Not an error.
		return json({ configured: false, ok: false, mode: 'heuristic' as const });
	}

	const base = url.replace(/\/$/, '');
	const t0 = Date.now();
	try {
		// Short timeout, no retries: a cold/asleep dyno should read as "unreachable now",
		// not block the footer. The app still falls back to heuristics in that case.
		const h = await getJSON<Health>(`${base}/health`, { timeoutMs: 2500, retries: 0 });
		return json({
			configured: true,
			ok: h.ok === true,
			mode: 'service' as const,
			tier: h.tier ?? null,
			rdkit: h.rdkit ?? null,
			version: h.version ?? null,
			latencyMs: Date.now() - t0
		});
	} catch {
		return json({ configured: true, ok: false, mode: 'service' as const, tier: null, latencyMs: Date.now() - t0 });
	}
};

export const config = { maxDuration: 10 };
