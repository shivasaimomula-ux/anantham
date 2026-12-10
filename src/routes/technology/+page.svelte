<script lang="ts">
	// NLP-forward technology page — maps to the DPIIT-recognised AI Industry / NLP sector.
	// Honest split: what is live today vs. what is on the roadmap.
	const nlp = [
		{
			h: 'Literature-corpus retrieval',
			state: 'Live',
			p: 'The engine queries the open biomedical literature in real time and weighs every compound–target–disease link by the depth of published evidence behind it.'
		},
		{
			h: 'Evidence extraction & scoring',
			state: 'Live',
			p: 'Retrieved text and structured records are reconciled into a scored evidence graph — each edge labelled measured, hypothesis, catalogue or heuristic.'
		},
		{
			h: 'Learned entity & relation extraction',
			state: 'Roadmap',
			p: 'Trained NLP models that read full-text literature to extract compound–target–disease relations directly, expanding coverage beyond curated records.'
		}
	];

	const stack = [
		{ h: 'Cheminformatics', p: 'In-browser RDKit (WASM) for structure handling, molecular descriptors and drug-likeness — computed on the client, no round-trip.' },
		{ h: 'Target reasoning', p: 'Goal-first discovery: curated protein-target bundles and mechanisms direct the pipeline toward a hypothesis and show their work.' },
		{ h: 'Real-time data integration', p: 'A real-time fan-out across chemical, bioactivity, protein, disease and literature indices — recomputed every query, never served from a stored answer.' },
		{ h: 'Provenance & clean-room', p: 'Request-scoped context lets the platform strip curated priors and validate a prediction on retrieval alone — and it refuses to present a cached empty as a result.' }
	];

	const roadmap = [
		'Learned ADMET & PK models replacing heuristic estimates',
		'Target-discovery models integrating single-cell & genomic foundation models (Gemma/C2S-class, TxGemma)',
		'NPClassifier-style automated marker detection',
		'Formulation optimisation learned from outcomes'
	];
	import ComputeStatus from '#lib/components/ComputeStatus.svelte';
</script>

<svelte:head>
	<title>Technology — HERBENZO</title>
	<meta
		name="description"
		content="HERBENZO's technology: an AI/NLP system that reads the scientific record, extracts structured evidence, and computes the path from natural bio-actives to targets, disease biology and formulations — live, reproducibly, with provenance."
	/>
</svelte:head>

<section class="thero">
	<div class="wrap">
		<div class="eyebrow">Technology</div>
		<h1 class="display">The drug-discovery stack,<br /><em>applied to natural products</em></h1>
		<p class="lede muted">
			HERBENZO assembles the tools and pipelines of modern drug discovery — evidence mining from the
			literature, cheminformatics, structure-based modeling and formulation science — and turns them
			on natural products: reading the scientific record, extracting structured evidence, and computing
			the path from bio-actives to protein targets, disease biology and formulations, reproducibly and
			with full provenance.
		</p>
		<div class="tags mono">
			<span>NLP</span><span>Machine learning</span><span>Cheminformatics</span><span>Real-time data integration</span><span>Molecular docking</span><span>Structure-based modeling</span><span>Formulation science</span>
		</div>
	</div>
</section>

<section class="nlp">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Natural-language processing</span>
			<h2 class="display">Reading the scientific record</h2>
			<p class="muted sub">Our DPIIT-recognised sector — the engine turns unstructured scientific text and open records into a scored, traceable evidence graph.</p>
		</div>
		<div class="ngrid">
			{#each nlp as n}
				<div class="ncard">
					<div class="nhead">
						<h3 class="display">{n.h}</h3>
						<span class="nstate mono" class:on={n.state === 'Live'}>{n.state}</span>
					</div>
					<p class="muted">{n.p}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="stack">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">The stack</span>
			<h2 class="display">What computes every answer</h2>
		</div>
		<div class="sgrid">
			{#each stack as s}
				<div class="scard">
					<h3 class="display">{s.h}</h3>
					<p class="muted">{s.p}</p>
				</div>
			{/each}
		</div>

		<div class="csblock">
			<div class="cshead">
				<span class="eyebrow">Compute service · live status</span>
				<p class="muted csnote">
					The prediction boundary runs either on the dedicated <code>ml-service</code> compute
					host or on the app&rsquo;s labeled local heuristics — checked live, right now:
				</p>
			</div>
			<ComputeStatus variant="panel" />
		</div>
	</div>
</section>

<section class="rm">
	<div class="wrap rmgrid">
		<div class="rmtext">
			<span class="eyebrow">AI / ML roadmap</span>
			<h2 class="display">From live informatics to learned models</h2>
			<p class="muted">
				The programme below is where the platform scales from real-time retrieval to trained models —
				the compute-bound work at the core of our R&amp;D. Full method and validation on the research
				page.
			</p>
			<a href="/research" class="btn btn-ghost">Read the research →</a>
		</div>
		<ul class="rmlist">
			{#each roadmap as r}
				<li class="mono">{r}</li>
			{/each}
		</ul>
	</div>
</section>

<section class="built">
	<div class="wrap">
		<p class="bline mono">
			Live, serverless and reproducible · WASM cheminformatics in-browser · request-scoped clean-room mode · no stored answers.
		</p>
		<div class="bcta">
			<a href="/explore" class="btn btn-solid">See it run live →</a>
			<a href="/company" class="btn btn-ghost">About the company</a>
		</div>
	</div>
</section>

<style>
	.wrap {
		max-width: 72rem;
	}
	.thero {
		padding-block: 5rem 3rem;
		text-align: center;
	}
	.thero h1 {
		font-size: clamp(2.2rem, 5vw, 3.6rem);
		line-height: 1.06;
		margin: 1rem 0 1.3rem;
		text-wrap: balance;
	}
	.thero h1 em {
		color: var(--jade);
		font-style: italic;
	}
	.lede {
		max-width: 46rem;
		margin: 0 auto;
		font-size: 1.02rem;
		line-height: 1.7;
	}
	.tags {
		display: flex;
		gap: 0.5rem;
		justify-content: center;
		flex-wrap: wrap;
		margin-top: 2rem;
	}
	.tags span {
		font-size: 0.64rem;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: var(--jade);
		border: 1px solid var(--jade-line, var(--line));
		border-radius: 999px;
		padding: 0.35rem 0.8rem;
	}

	.shead {
		text-align: center;
		margin-bottom: 2.4rem;
	}
	.shead h2 {
		font-size: clamp(1.6rem, 3vw, 2.3rem);
		margin: 0.5rem 0 0;
	}
	.shead .sub {
		max-width: 42rem;
		margin: 0.8rem auto 0;
		font-size: 0.9rem;
	}

	.nlp {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		margin-top: 2rem;
		background: var(--ink-1);
	}
	.ngrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.ncard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-2);
	}
	.nhead {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 0.6rem;
		margin-bottom: 0.5rem;
	}
	.ncard h3 {
		font-size: 1.12rem;
		color: var(--bone);
		margin: 0;
	}
	.nstate {
		font-size: 0.56rem;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: var(--bone-dim);
		border: 1px solid var(--line-strong, var(--line));
		border-radius: 999px;
		padding: 0.18rem 0.5rem;
		flex-shrink: 0;
	}
	.nstate.on {
		color: var(--jade);
		border-color: var(--jade);
	}
	.ncard p {
		font-size: 0.86rem;
		line-height: 1.6;
		margin: 0;
	}

	.stack {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
	}
	.sgrid {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 1rem;
	}
	.scard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-1);
	}
	.scard h3 {
		font-size: 1.15rem;
		color: var(--jade);
		margin: 0 0 0.4rem;
	}
	.scard p {
		font-size: 0.88rem;
		line-height: 1.6;
		margin: 0;
	}

	.csblock {
		margin-top: 2rem;
		max-width: 44rem;
	}
	.cshead {
		margin-bottom: 0.9rem;
	}
	.csnote {
		font-size: 0.86rem;
		line-height: 1.6;
		margin: 0.5rem 0 0;
	}
	.csnote code {
		font-family: var(--font-mono);
		font-size: 0.8em;
		color: var(--brass);
	}

	.rm {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.rmgrid {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 2.5rem;
		align-items: center;
	}
	.rmtext h2 {
		font-size: clamp(1.5rem, 3vw, 2.1rem);
		margin: 0.5rem 0 0.8rem;
	}
	.rmtext p {
		font-size: 0.92rem;
		line-height: 1.7;
		margin-bottom: 1.2rem;
	}
	.rmlist {
		list-style: none;
		margin: 0;
		padding: 0;
		display: flex;
		flex-direction: column;
		gap: 0.6rem;
	}
	.rmlist li {
		border: 1px dashed var(--line-strong, var(--line));
		border-radius: var(--radius);
		padding: 0.9rem 1rem;
		font-size: 0.78rem;
		color: var(--bone);
		background: var(--ink-2);
		line-height: 1.5;
	}

	.built {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		text-align: center;
	}
	.bline {
		font-size: 0.72rem;
		color: var(--bone-dim);
		letter-spacing: 0.03em;
		max-width: 44rem;
		margin: 0 auto 1.6rem;
		line-height: 1.7;
	}
	.bcta {
		display: flex;
		gap: 0.8rem;
		justify-content: center;
		flex-wrap: wrap;
	}

	@media (max-width: 860px) {
		.ngrid,
		.sgrid,
		.rmgrid {
			grid-template-columns: 1fr;
		}
	}
</style>
