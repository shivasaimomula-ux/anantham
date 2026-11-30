// UI-facing abstraction of the integrated data layer.
//
// The platform presents a single, unified proprietary surface. These maps convert the
// internal / third-party source names into the names stakeholders see. This is a DISPLAY
// layer only — backend data-fetching is unchanged and nothing here deletes a source.

export const SOURCE_LABELS: Record<string, string> = {
	LOTUS: 'Botanical Index',
	Catalogue: 'Curated Library',
	Wikidata: 'Botanical Index',
	PubChem: 'Chemical Registry',
	RDKit: 'Cheminformatics Engine',
	ChEMBL: 'Bioactivity Index',
	UniProt: 'Protein Reference',
	'Open Targets': 'Disease Association Index',
	OpenTargets: 'Disease Association Index',
	AlphaFold: 'Structure Models',
	PubMed: 'Literature Corpus',
	NCBI: 'Literature Corpus',
	openFDA: 'Regulatory Index'
};

/** Map one internal source name to its proprietary label. */
export function sourceLabel(name: string): string {
	return SOURCE_LABELS[name] ?? name;
}

const NAME_RE = /\b(LOTUS|PubChem|ChEMBL|UniProt|Open Targets|OpenTargets|AlphaFold|PubMed|Wikidata|NCBI|openFDA|RDKit|EBI)\b/g;

/**
 * Sanitize a free-text string for display: swap any third-party source name for its
 * proprietary label and strip backend-specific identifiers/jargon (property codes,
 * "InChIKey", "pChEMBL", "accession") that would reveal the underlying databases.
 * Used on backend-generated copy (e.g. the reasoning chain) so the UI stays abstract
 * without editing the pipeline logic.
 */
export function abstractText(s: string): string {
	if (!s) return s;
	let out = s.replace(NAME_RE, (m) => SOURCE_LABELS[m] ?? m);
	out = out
		.replace(/\bP703\b/g, 'occurrence link')
		.replace(/\bP\d{3,4}\b/g, 'record')
		.replace(/\bInChIKey\b/gi, 'structure key')
		.replace(/\bpChEMBL\b/gi, 'potency')
		.replace(/\baccession\b/gi, 'reference id')
		.replace(/\s{2,}/g, ' ')
		.replace(/\s+([.;,])/g, '$1');
	return out.trim();
}
