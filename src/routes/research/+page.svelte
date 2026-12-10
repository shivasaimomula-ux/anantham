<script lang="ts">
	import { DATASET_METRICS, fmtMetric } from '#lib/data/metrics';

	// Validation ladder — honest TRL framing. in-silico is live today; the wet-lab
	// tiers are the R&D programme the platform is built to feed.
	const ladder = [
		{
			tier: 'In silico',
			state: 'Operational',
			trl: 'TRL 4–5',
			body: 'Live pipeline: plant → compound → protein target → disease association → formulation, computed on open scientific data with every claim traced to its primary record and labelled hypothesis vs. measured.'
		},
		{
			tier: 'In vitro',
			state: 'Next',
			trl: 'TRL 4',
			body: 'Target-binding and cell assays that test the mechanisms the platform predicts — the first wet-lab confirmation that a computed plant→target link is real.'
		},
		{
			tier: 'In vivo / clinical',
			state: 'Planned',
			trl: 'TRL 2–3 → up',
			body: 'Pharmacology and, for product claims, human studies in the regulated nutraceutical / cosmeceutical / Indian traditional medicine lanes — not drug trials.'
		}
	];

	const methods = [
		{
			h: 'Convergence as a data signal',
			p: 'A plant used for the same indication across independent traditions (Ayurveda, TCM, Western herbalism) is treated as a pre-registered, human-scale prior — a hypothesis to resolve mechanistically, not folklore to repeat.'
		},
		{
			h: 'Live computation, no stored answers',
			p: 'Every dossier is recomputed against current open databases at query time. Nothing is cached as a result and presented as fact — a reproducibility guarantee most informatics tools cannot make.'
		},
		{
			h: 'Provenance & an honesty engine',
			p: 'Each value is tagged by source class — measured, hypothesis, catalogue or heuristic — and a clean-room mode strips curated priors so a prediction can be validated on retrieval alone. The platform refuses to invent a number it cannot source.'
		},
		{
			h: 'Goal-first target reasoning',
			p: 'Discovery is directed by a therapeutic goal — a curated protein-target bundle and mechanism of action — so the pipeline reasons toward a hypothesis and shows its work, rather than returning an undirected list.'
		}
	];

	// AI/ML research roadmap — the compute-hungry programme that credits would fund.
	const ml = [
		{ h: 'Learned ADMET & PK models', p: 'Trained predictors for absorption, metabolism, permeability and exposure, replacing today’s heuristic estimates.' },
		{ h: 'Target-discovery models', p: 'Integrating single-cell and genomic foundation models (e.g. Gemma/C2S-class, TxGemma) to propose and rank novel plant→target hypotheses.' },
		{ h: 'Automated marker detection', p: 'NPClassifier-style structural classification to surface a species’ signature actives without manual curation.' },
		{ h: 'Formulation optimisation', p: 'Route-aware excipient matching learned from outcomes, moving from rules to a trained design policy.' }
	];
</script>

<svelte:head>
	<title>Research — HERBENZO</title>
	<meta
		name="description"
		content="HERBENZO is an AI-native R&D platform for computational natural-product discovery: a reproducible, provenance-first pipeline from traditional-medicine priors to validated molecular mechanisms and formulations."
	/>
</svelte:head>

<section class="rhero">
	<div class="wrap">
		<div class="eyebrow">Research &amp; science</div>
		<h1 class="display">
			An AI-native R&amp;D platform for<br /><em>computational natural-product discovery</em>
		</h1>
		<p class="lede muted">
			HERBENZO is a deep-tech research programme, not a catalogue. We treat centuries of
			traditional-medicine convergence as a scientific prior and resolve it — live, reproducibly,
			and with full provenance — into molecules, protein targets, disease biology and testable
			formulations. The platform is the instrument; validated mechanisms are the output.
		</p>
		<div class="tags mono">
			<span>Computational biology</span><span>Cheminformatics</span><span>Machine learning</span><span>Open scientific data</span>
		</div>
	</div>
</section>

<section class="thesis">
	<div class="wrap tgrid">
		<div class="tcard accent">
			<div class="k mono">Research thesis</div>
			<p>
				The defensible layer in natural-product medicine is not another brand — it is the
				<b class="hl">reproducible evidence-and-provenance engine</b> beneath all of them. We build it.
			</p>
		</div>
		<div class="tcard">
			<div class="k mono">Maturity</div>
			<p><b class="hl">Platform TRL 4–5</b> — validated in a relevant environment, live and producing dossiers. Products TRL 2–3. Pre-revenue, R&amp;D stage.</p>
		</div>
		<div class="tcard">
			<div class="k mono">Domain</div>
			<p>Computational drug &amp; formulation discovery across the <b class="hl">nutraceutical, cosmeceutical and Indian traditional medicine</b> lanes — structure/function science, not drug claims.</p>
		</div>
	</div>
</section>

<section class="method">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Method</span>
			<h2 class="display">How we do science on the platform</h2>
		</div>
		<div class="mgrid">
			{#each methods as m}
				<div class="mcard">
					<h3 class="display">{m.h}</h3>
					<p class="muted">{m.p}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="ladder">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Validation framework</span>
			<h2 class="display">From computed hypothesis to wet-lab evidence</h2>
			<p class="muted sub">Each tier confirms the last. We state our maturity honestly — the credibility is in the method, not in overclaiming.</p>
		</div>
		<div class="lgrid">
			{#each ladder as l}
				<div class="lcard">
					<div class="lhead">
						<span class="ltier display">{l.tier}</span>
						<span class="lstate mono" class:on={l.state === 'Operational'}>{l.state}</span>
					</div>
					<div class="ltrl mono">{l.trl}</div>
					<p class="muted">{l.body}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="mlsec">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">AI &amp; compute roadmap</span>
			<h2 class="display">Where the research is compute-bound</h2>
			<p class="muted sub">The programme below is where HERBENZO scales from live informatics to learned models — the work that needs cloud and accelerated compute.</p>
		</div>
		<div class="mlgrid">
			{#each ml as m}
				<div class="mlcard">
					<h3 class="display">{m.h}</h3>
					<p class="muted">{m.p}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="scale">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Data foundation</span>
			<h2 class="display">Built on open scientific data</h2>
		</div>
		<div class="sgrid">
			{#each DATASET_METRICS as m}
				<div class="scard">
					<div class="snum display">{fmtMetric(m.planned)}</div>
					<div class="slabel">{m.label}</div>
					<div class="ssub muted">{m.sub}</div>
					<div class="scur mono">{m.current.toLocaleString()} curated · {fmtMetric(m.planned)} addressable</div>
				</div>
			{/each}
		</div>
	</div>
</section>

<!-- Honest placeholders: the user must supply real content. Clearly marked. -->
<section class="pubs">
	<div class="wrap pgrid">
		<div class="pcol">
			<span class="eyebrow">Outputs</span>
			<h2 class="display">Technical reports &amp; preprints</h2>
			<p class="muted">
				Peer-facing write-ups of our method and validated product dossiers.
			</p>
			<div class="ph mono">⟶ To be published. Add real preprints / technical notes / dossier summaries here — do not list work that does not exist.</div>
		</div>
		<div class="pcol">
			<span class="eyebrow">Team &amp; affiliations</span>
			<h2 class="display">Who builds it</h2>
			<p class="muted">
				Founding research team spanning traditional medicine, cheminformatics and software.
			</p>
			<div class="ph mono">⟶ Add real founder &amp; advisor names, credentials and any institutional / incubator affiliations. This is the single strongest credibility signal for reviewers.</div>
		</div>
	</div>
</section>

<section class="collab">
	<div class="wrap">
		<h2 class="display">Collaborate with the research programme</h2>
		<p class="muted">
			Open to research partners, design partners and validation collaborators.
		</p>
		<div class="ccta">
			<a href="/explore" class="btn btn-solid">Explore the platform →</a>
			<a href="mailto:hello@herbenzo.com" class="btn btn-ghost">hello@herbenzo.com</a>
		</div>
	</div>
</section>

<style>
	.wrap {
		max-width: 72rem;
	}
	.rhero {
		padding-block: 5rem 3rem;
		text-align: center;
	}
	.rhero h1 {
		font-size: clamp(2.2rem, 5vw, 3.8rem);
		line-height: 1.05;
		margin: 1rem 0 1.4rem;
		text-wrap: balance;
	}
	.rhero h1 em {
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

	.thesis {
		padding-block: 2rem 1rem;
	}
	.tgrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.tcard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.4rem;
		background: var(--ink-2);
	}
	.tcard.accent {
		border-color: var(--jade-line, var(--jade));
		background: linear-gradient(180deg, var(--ink-2), var(--ink-1));
	}
	.tcard .k {
		font-size: 0.62rem;
		letter-spacing: 0.16em;
		text-transform: uppercase;
		color: var(--brass);
		margin-bottom: 0.7rem;
	}
	.tcard p {
		font-size: 0.92rem;
		line-height: 1.6;
		margin: 0;
	}
	.hl {
		color: var(--jade);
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
		max-width: 40rem;
		margin: 0.8rem auto 0;
		font-size: 0.9rem;
	}

	.method,
	.mlsec {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		margin-top: 3rem;
	}
	.mgrid {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 1rem;
	}
	.mcard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-1);
	}
	.mcard h3 {
		font-size: 1.2rem;
		color: var(--bone);
		margin: 0 0 0.5rem;
	}
	.mcard p {
		font-size: 0.9rem;
		line-height: 1.65;
		margin: 0;
	}

	.ladder {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.lgrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.lcard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.4rem;
		background: var(--ink-2);
	}
	.lhead {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 0.6rem;
	}
	.ltier {
		font-size: 1.25rem;
		color: var(--bone);
	}
	.lstate {
		font-size: 0.58rem;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: var(--bone-dim);
		border: 1px solid var(--line-strong, var(--line));
		border-radius: 999px;
		padding: 0.2rem 0.6rem;
	}
	.lstate.on {
		color: var(--jade);
		border-color: var(--jade);
	}
	.ltrl {
		font-size: 0.64rem;
		color: var(--brass);
		letter-spacing: 0.06em;
		margin: 0.5rem 0 0.8rem;
	}
	.lcard p {
		font-size: 0.86rem;
		line-height: 1.6;
		margin: 0;
	}

	.mlgrid {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 1rem;
	}
	.mlcard {
		border: 1px dashed var(--line-strong, var(--line));
		border-radius: var(--radius);
		padding: 1.4rem;
		background: var(--ink-2);
	}
	.mlcard h3 {
		font-size: 1.1rem;
		color: var(--jade);
		margin: 0 0 0.4rem;
	}
	.mlcard p {
		font-size: 0.86rem;
		line-height: 1.6;
		margin: 0;
	}

	.scale {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
	}
	.sgrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.scard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 2rem 1.2rem;
		background: var(--ink-1);
		text-align: center;
	}
	.snum {
		font-size: clamp(2.4rem, 5vw, 3.2rem);
		line-height: 1;
		color: var(--jade);
	}
	.slabel {
		font-size: 1.05rem;
		color: var(--bone);
		margin-top: 0.5rem;
	}
	.ssub {
		font-size: 0.82rem;
		margin: 0.25rem 0 0.7rem;
	}
	.scur {
		font-size: 0.6rem;
		color: var(--brass);
		letter-spacing: 0.04em;
	}

	.pubs {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.pgrid {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 2rem;
	}
	.pcol h2 {
		font-size: 1.5rem;
		margin: 0.4rem 0 0.6rem;
	}
	.pcol p {
		font-size: 0.9rem;
		line-height: 1.6;
	}
	.ph {
		margin-top: 1rem;
		font-size: 0.68rem;
		line-height: 1.5;
		color: var(--bone-faint);
		border: 1px dashed var(--line-strong, var(--line));
		border-radius: var(--radius);
		padding: 0.9rem;
		background: var(--ink-2);
	}

	.collab {
		padding-block: 4.5rem;
		border-top: 1px solid var(--line);
		text-align: center;
	}
	.collab h2 {
		font-size: clamp(1.6rem, 3vw, 2.2rem);
		margin: 0 0 0.6rem;
	}
	.collab p {
		font-size: 0.95rem;
		max-width: 34rem;
		margin: 0 auto;
	}
	.ccta {
		display: flex;
		gap: 0.8rem;
		justify-content: center;
		flex-wrap: wrap;
		margin-top: 1.8rem;
	}

	@media (max-width: 860px) {
		.tgrid,
		.lgrid,
		.sgrid,
		.mgrid,
		.mlgrid,
		.pgrid {
			grid-template-columns: 1fr;
		}
	}
</style>
