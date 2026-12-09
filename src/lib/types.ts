// Shared client-facing shapes (no server imports, safe to use in components).

export type DiseaseLink = { id: string; name: string; score: number };

export type CompoundTargetRef = {
	accession: string;
	score: number;
	evidence: string;
	mechanism?: string;
};

export type CompoundOut = {
	cid: number;
	name: string;
	formula: string | null;
	mw: number | null;
	xlogp: number | null;
	tpsa: number | null;
	inchikey: string | null;
	iupac: string | null;
	smiles: string | null;
	chemblId: string | null;
	literature: number;
	targets: CompoundTargetRef[];
};

export type TargetOut = {
	accession: string;
	prefName: string;
	gene: string | null;
	proteinName: string;
	ensembl: string | null;
	category: string | null;
	score: number;
	diseases: DiseaseLink[];
	docking?: DockingEvidence | null; // pre-computed Vina evidence, when we hold it for this accession
};

// Computed (pre-computed, reproducible) structure-based docking evidence attached
// to a protein target. PREDICTED affinity in kcal/mol — never a measured Kd/IC50,
// and never a live per-request result.
export type DockingLigand = { name: string | null; affinity: number; modes: number[] };
export type DockingEvidence = {
	accession: string;
	name: string | null;
	pdbId: string | null;
	chain: string | null;
	engine: string | null;
	exhaustiveness: number | null;
	seed: number | null;
	pocketSource: string | null;
	control: { name: string | null; affinity: number } | null;
	controlOutranked: boolean; // best botanical scored stronger than the native control
	best: DockingLigand | null;
	ligands: DockingLigand[];
	caveat: string | null; // known scoring limitation for this target (e.g. metalloenzyme)
	generatedAt: string | null;
	label: string;
	source?: string;
};

export type Edge = { compound: string; target: string; score: number; evidence: string };

export type Tradition = { system: string; uses: string[]; note?: string };

export type PlantProfile = {
	plant: {
		slug: string;
		common: string;
		scientific: string;
		family: string;
		blurb: string;
		taxon: { rank: string; wikidata?: string; ncbi?: number };
		traditions: Tradition[];
	};
	compounds: CompoundOut[];
	targets: TargetOut[];
	edges: Edge[];
	literature: { count: number; url: string };
	sources: string[];
	generatedAt: string;
};

// Progressive-loading halves of a profile: the fast base renders immediately,
// the targets layer streams in from a separate (time-budgeted) endpoint.
export type Provenance = { store: boolean; fetchedAt: string | null; datasets: string[] };
export type PlantBase = Omit<PlantProfile, 'targets' | 'edges'> & { provenance?: Provenance };
export type PlantTargets = {
	targets: TargetOut[];
	edges: Edge[];
	compoundTargets: Record<number, CompoundTargetRef[]>;
	compoundChembl: Record<number, string | null>;
	partial: boolean;
	provenance?: Provenance;
};

// Client-side computed descriptors (RDKit) merged onto a compound for display.
export type Descriptors = {
	mw: number;
	alogp: number;
	hba: number;
	hbd: number;
	psa: number;
	rotb: number;
	arom: number;
	fractionCsp3: number;
	rings: number;
	heavy: number;
	atoms: number;
	mr: number;
	aromaticProportion: number;
	alerts: number;
	qed: number;
	lipinskiViolations: number;
	svg: string;
};

export type EnrichedCompound = CompoundOut & { desc?: Descriptors; qedClass?: string };
