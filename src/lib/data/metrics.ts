// Dataset-scale metrics surfaced across the UI.
//
// `current` is computed from the platform's own curated index (so it stays honest and
// updates automatically as the catalogue grows). `planned` is the addressable scale of
// the integrated data layer the platform expands toward — tune these three figures in
// ONE place here; nothing else hard-codes them.
import { PLANTS } from './plants';
import { GOALS } from './goals';

const curatedPlants = PLANTS.length;
const curatedCompounds = new Set(PLANTS.flatMap((p) => p.compounds.map((c) => c.name.trim().toLowerCase()))).size;
const curatedProteins = new Set(GOALS.flatMap((g) => g.targets.map((t) => t.acc))).size;

export type Metric = {
	key: 'botanical' | 'chemical' | 'protein';
	label: string;
	sub: string;
	current: number;
	planned: number;
};

export const DATASET_METRICS: Metric[] = [
	{ key: 'botanical', label: 'Botanical records', sub: 'plants & herbs indexed', current: curatedPlants, planned: 50000 },
	{ key: 'chemical', label: 'Chemical structures', sub: 'compounds & molecular structures', current: curatedCompounds, planned: 270000 },
	{ key: 'protein', label: 'Protein targets', sub: 'protein molecules & structures', current: curatedProteins, planned: 20000 }
];

/** Compact display, e.g. 50000 → "50k+", 270000 → "270k+", 7 → "7". */
export function fmtMetric(n: number): string {
	if (n >= 1_000_000) return Math.round(n / 1_000_000) + 'M+';
	if (n >= 1000) return Math.round(n / 1000) + 'k+';
	return String(n);
}
