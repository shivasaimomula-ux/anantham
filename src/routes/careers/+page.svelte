<script lang="ts">
	const CAREERS_EMAIL = 'careers@herbenzo.com';

	const values = [
		{ h: 'Research-led', p: 'We are a DPIIT-recognised R&D company. The work is genuine — computational biology, cheminformatics and machine learning — not marketing dressed as science.' },
		{ h: 'Provenance over hype', p: 'Every claim is traceable and labelled hypothesis vs. measured. We would rather say "we don’t know yet" than invent a number. That honesty is the product.' },
		{ h: 'Broad impact', p: 'Natural bio-actives for human health, from discovery through formulation to production — a wide spectrum with one discovery backbone.' }
	];

	// Disciplines we grow in — honest areas of interest, not fabricated open reqs.
	// Add specific openings as they are confirmed.
	const areas = [
		{ t: 'AI / ML & NLP', d: 'Literature-corpus mining, evidence extraction, learned ADMET/PK and target-discovery models.' },
		{ t: 'Computational biology & cheminformatics', d: 'Target reasoning, structure handling, molecular property prediction, pipeline science.' },
		{ t: 'Platform & full-stack engineering', d: 'The discovery platform — data integration, APIs, performance and reliability.' },
		{ t: 'Formulation & natural-product science', d: 'Route-aware formulation design and the wet-lab validation programme.' },
		{ t: 'Clinical & traditional-medicine expertise', d: 'Medical doctors (MD / MBBS), Pharm.D / clinical pharmacists and Ayurveda physicians (BAMS) — grounding evidence review, safety and formulation in clinical and classical practice.' }
	];

	const mailto = (role: string) =>
		`mailto:${CAREERS_EMAIL}?subject=${encodeURIComponent('Application — ' + role)}`;
</script>

<svelte:head>
	<title>Careers — HERBENZO</title>
	<meta
		name="description"
		content="Join HERBENZO — a DPIIT-recognised startup (AI & NLP sector) bringing modern drug-discovery methods to natural-product discovery, formulation and production. Open applications: careers@herbenzo.com."
	/>
</svelte:head>

<section class="chero">
	<div class="wrap">
		<div class="eyebrow">Careers</div>
		<h1 class="display">Build the evidence layer for<br /><em>natural-product science</em></h1>
		<p class="lede muted">
			We are an early, research-led team bringing modern drug-discovery methods to natural products —
			turning open scientific evidence into validated bio-actives, targets and formulations. If you
			want hard scientific problems, real ownership and a high bar for honesty, we would like to hear
			from you.
		</p>
		<div class="hcta">
			<a href={mailto('General')} class="btn btn-solid">Apply — {CAREERS_EMAIL} →</a>
			<a href="/company" class="btn btn-ghost">About the company</a>
		</div>
	</div>
</section>

<section class="vals">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Why HERBENZO</span>
			<h2 class="display">What working here is actually like</h2>
		</div>
		<div class="vgrid">
			{#each values as v}
				<div class="vcard">
					<h3 class="display">{v.h}</h3>
					<p class="muted">{v.p}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="areas">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Where we're growing</span>
			<h2 class="display">Disciplines we hire in</h2>
			<p class="muted sub">We take open applications across these areas year-round. Tell us what you'd build and point us at your work.</p>
		</div>
		<div class="agrid">
			{#each areas as a}
				<a class="acard" href={mailto(a.t)}>
					<h3 class="display">{a.t}</h3>
					<p class="muted">{a.d}</p>
					<span class="apply mono">Apply →</span>
				</a>
			{/each}
		</div>
	</div>
</section>

<section class="open">
	<div class="wrap">
		<h2 class="display">Don't see your exact role?</h2>
		<p class="muted">
			We're small and growing — if you're excellent and the mission fits, reach out anyway. Internships
			and research collaborations welcome too.
		</p>
		<div class="octa">
			<a href={mailto('General — open application')} class="btn btn-solid">Email {CAREERS_EMAIL} →</a>
		</div>
		<p class="note mono">Include a short note on what you'd work on and a link to your work (GitHub, papers, portfolio).</p>
	</div>
</section>

<style>
	.wrap {
		max-width: 72rem;
	}
	.chero {
		padding-block: 5rem 3rem;
		text-align: center;
	}
	.chero h1 {
		font-size: clamp(2.2rem, 5vw, 3.6rem);
		line-height: 1.06;
		margin: 1rem 0 1.3rem;
		text-wrap: balance;
	}
	.chero h1 em {
		color: var(--jade);
		font-style: italic;
	}
	.lede {
		max-width: 44rem;
		margin: 0 auto;
		font-size: 1.02rem;
		line-height: 1.7;
	}
	.hcta,
	.octa {
		display: flex;
		gap: 0.8rem;
		justify-content: center;
		flex-wrap: wrap;
		margin-top: 1.8rem;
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

	.vals {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		margin-top: 2rem;
		background: var(--ink-1);
	}
	.vgrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.vcard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-2);
	}
	.vcard h3 {
		font-size: 1.2rem;
		color: var(--bone);
		margin: 0 0 0.5rem;
	}
	.vcard p {
		font-size: 0.88rem;
		line-height: 1.6;
		margin: 0;
	}

	.areas {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
	}
	.agrid {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: 1rem;
	}
	.acard {
		display: block;
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-1);
		transition:
			border-color 0.18s,
			transform 0.18s;
	}
	.acard:hover {
		border-color: var(--jade);
		transform: translateY(-2px);
	}
	.acard h3 {
		font-size: 1.15rem;
		color: var(--jade);
		margin: 0 0 0.4rem;
	}
	.acard p {
		font-size: 0.86rem;
		line-height: 1.6;
		margin: 0 0 0.8rem;
	}
	.apply {
		font-size: 0.66rem;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--brass);
	}

	.open {
		padding-block: 4.5rem;
		border-top: 1px solid var(--line);
		text-align: center;
		background: var(--ink-1);
	}
	.open h2 {
		font-size: clamp(1.5rem, 3vw, 2.1rem);
		margin: 0 0 0.6rem;
	}
	.open p {
		font-size: 0.95rem;
		max-width: 36rem;
		margin: 0 auto;
	}
	.note {
		font-size: 0.66rem;
		color: var(--bone-faint);
		margin-top: 1.2rem;
	}

	@media (max-width: 860px) {
		.vgrid,
		.agrid {
			grid-template-columns: 1fr;
		}
	}
</style>
