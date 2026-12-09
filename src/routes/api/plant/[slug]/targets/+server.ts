import { json, error } from '@sveltejs/kit';
import { getPlantBase, getPlantTargets } from '#lib/server/orchestrate';
import { readTargets, writeProfile } from '#lib/server/store';
import { hasDb } from '#lib/server/db';
import { dockingForAccession } from '#lib/data/docking';
import type { PlantTargets } from '#lib/types';
import type { RequestHandler } from './$types';

// Overlay pre-computed structure-based docking evidence onto any target we hold it
// for (keyed by UniProt accession). This is reference data layered at serve time —
// it is never persisted into the store, so the evidence always tracks the committed
// index rather than a stale snapshot.
function withDocking(t: PlantTargets): PlantTargets {
	return { ...t, targets: t.targets.map((tg) => ({ ...tg, docking: dockingForAccession(tg.accession) })) };
}

// Serving path for the SLOW half (targets). Store-first (instant, immune to a
// ChEMBL/EBI outage); otherwise resolve live, time-budgeted, and write the full
// profile (base + targets) through to the store on first view.
export const GET: RequestHandler = async ({ params, setHeaders }) => {
	const stored = await readTargets(params.slug).catch(() => null);
	if (stored) {
		setHeaders({ 'cache-control': 'public, max-age=300' });
		return json(withDocking(stored));
	}
	const targets = await getPlantTargets(params.slug);
	if (!targets) throw error(404, `Unknown plant: ${params.slug}`);
	if (hasDb()) {
		const base = await getPlantBase(params.slug).catch(() => null);
		if (base) await writeProfile(base, targets).catch(() => {}); // persist full profile (without the overlay)
	}
	setHeaders({ 'cache-control': targets.partial ? 'public, max-age=30' : 'public, max-age=300' });
	return json({ ...withDocking(targets), provenance: { store: false, fetchedAt: new Date().toISOString(), datasets: ['ChEMBL', 'UniProt', 'Open Targets'] } });
};

export const config = { maxDuration: 60 };
