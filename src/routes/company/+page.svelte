<script lang="ts">
	// Real, verifiable registration facts — from the DPIIT Certificate of Recognition.
	// Do not alter these without the source document.
	const entity = {
		legal: 'HERBENZO Ayurvedic and Herbal Private Limited',
		type: 'Private Limited Company',
		incorporated: '10 Nov 2025',
		dpipp: 'DIPP242006',
		sector: 'AI Industry · NLP sector',
		recognisedBy: 'DPIIT, Ministry of Commerce & Industry, Govt. of India',
		validUpto: '09 Nov 2035',
		domain: 'herbenzo.com',
		email: 'hello@herbenzo.com'
	};

	const facts = [
		{ k: 'Legal entity', v: entity.legal },
		{ k: 'Structure', v: entity.type },
		{ k: 'Incorporated', v: entity.incorporated },
		{ k: 'DPIIT recognition', v: entity.dpipp },
		{ k: 'Recognised sector', v: entity.sector },
		{ k: 'Recognised by', v: entity.recognisedBy },
		{ k: 'Recognition valid to', v: entity.validUpto }
	];

	const charter = [
		{ h: 'Discovery', p: 'Applies the modern drug-discovery toolkit — literature and evidence mining, cheminformatics and target modeling — to map natural bio-actives to protein targets, disease biology and formulations.' },
		{ h: 'Formulation', p: 'Route-aware design of evidence-backed formulations for human health — nutraceutical, cosmeceutical and Indian traditional medicine lanes.' },
		{ h: 'Production & manufacturing', p: 'A vertically-integrated charter spanning plant- and animal-derived natural products for human consumption — from validated formulation to finished product.' }
	];
</script>

<svelte:head>
	<title>Company — HERBENZO</title>
	<meta
		name="description"
		content="HERBENZO Ayurvedic and Herbal Private Limited is a DPIIT-recognised startup (DIPP242006, AI & NLP sector) bringing the modern drug-discovery toolkit — evidence mining, cheminformatics and target modeling — to natural-product discovery, formulation and production."
	/>
</svelte:head>

<section class="chero">
	<div class="wrap">
		<div class="eyebrow">Company</div>
		<h1 class="display">Bringing modern drug discovery<br /><em>to natural products</em></h1>
		<p class="lede muted">
			HERBENZO is building a science-driven natural-product innovation company. We connect
			India's traditional medicinal-plant knowledge with modern computational biology, AI and
			formulation sciences. Our aim is to identify promising botanical ingredients, evaluate the
			scientific and regulatory evidence, develop differentiated products, validate them with
			qualified research partners, and take suitable products to market.
		</p>
	</div>
</section>

<section class="charter">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Charter</span>
			<h2 class="display">A broad spectrum, one discovery backbone</h2>
			<p class="muted sub">The company's scope spans discovery through manufacturing of natural products for human consumption — unified by one discovery platform at its core.</p>
		</div>
		<div class="cgrid">
			{#each charter as c, i}
				<div class="ccard">
					<div class="cnum display">{i + 1}</div>
					<h3 class="display">{c.h}</h3>
					<p class="muted">{c.p}</p>
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="platform">
	<div class="wrap">
		<span class="eyebrow">The platform</span>
		<h2 class="display">Ananthsanjeevani — the discovery engine</h2>
		<p class="muted pmax">
			Our platform computes, with full provenance, the path from natural sources to
			molecules, protein targets, disease associations and testable formulations, producing
			validated product dossiers.
		</p>
		<div class="pcta">
			<a href="/research" class="btn btn-solid">Read the research →</a>
			<a href="/explore" class="btn btn-ghost">Explore the platform</a>
		</div>
	</div>
</section>

<section class="team">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Founding team</span>
			<h2 class="display">The people behind HERBENZO</h2>
		</div>
		<div class="teamgrid">
			<article class="pcard">
				<div class="pavatar a1" aria-hidden="true">SM</div>
				<div class="pbody">
					<h3 class="display">Shiva Sai Momula</h3>
					<div class="prole mono">Founder &amp; CEO</div>
					<p class="muted">
						A pharmacist with a love for connecting old wisdom and new science. Trained in
						pharmacy and health science abroad, he started HERBENZO to make trusted Ayurveda
						available to the world.
					</p>
				</div>
			</article>
			<article class="pcard">
				<div class="pavatar a2" aria-hidden="true">SM</div>
				<div class="pbody">
					<h3 class="display">Sampath Momula</h3>
					<div class="prole mono">Co-Founder &amp; Chief Medical Officer</div>
					<p class="muted">
						A practicing pediatrician who makes sure every formulation is safe and sound. He
						brings the care of a doctor to everything HERBENZO creates, especially for families.
					</p>
				</div>
			</article>
		</div>
		<a class="hiring" href="/careers">We're hiring — see careers →</a>
	</div>
</section>

<style>
	.wrap {
		max-width: 72rem;
	}
	.chero {
		padding-block: 5rem 2.5rem;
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
		max-width: 46rem;
		margin: 0 auto;
		font-size: 1.02rem;
		line-height: 1.7;
	}

	.pmax {
		max-width: 46rem;
	}
	.team {
		padding-block: 2.5rem 4.5rem;
	}
	.shead {
		margin-bottom: 1.8rem;
	}
	.teamgrid {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 1.5rem;
	}
	.pcard {
		border: 1px solid var(--ink-3);
		border-radius: 18px;
		overflow: hidden;
		background: var(--ink-2);
		display: flex;
		flex-direction: column;
	}
	.pavatar {
		height: 170px;
		display: grid;
		place-items: center;
		font-family: var(--font-display);
		font-size: 3.6rem;
		font-weight: 600;
		letter-spacing: 0.04em;
		color: rgba(18, 58, 40, 0.34);
	}
	.pavatar.a1 {
		background: linear-gradient(150deg, #bfe3c9, #eaf4de);
	}
	.pavatar.a2 {
		background: linear-gradient(150deg, #efe0b0, #d0e8d0);
	}
	.pbody {
		padding: 1.4rem 1.5rem 1.7rem;
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}
	.pbody h3 {
		font-size: 1.5rem;
	}
	.prole {
		color: var(--brass);
		text-transform: uppercase;
		letter-spacing: 0.08em;
		font-size: 0.72rem;
		font-weight: 600;
	}
	.pbody p {
		margin: 0.3rem 0 0;
		line-height: 1.6;
	}
	.hiring {
		display: inline-block;
		margin-top: 1.7rem;
		color: var(--jade);
		font-weight: 600;
	}
	@media (max-width: 640px) {
		.teamgrid {
			grid-template-columns: 1fr;
		}
		.pavatar {
			height: 150px;
		}
	}

	.reg {
		padding-block: 2rem 4rem;
	}
	.reggrid {
		display: grid;
		grid-template-columns: 1.1fr 0.9fr;
		gap: 2rem;
		align-items: center;
	}
	.regcard {
		border: 1px solid var(--jade-line, var(--line-strong, var(--line)));
		border-radius: var(--radius);
		background: linear-gradient(180deg, var(--ink-2), var(--ink-1));
		padding: 1.6rem;
	}
	.regtop {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 0.6rem;
		margin-bottom: 1rem;
	}
	.badge {
		font-size: 0.6rem;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: var(--ink);
		background: var(--jade);
		border-radius: 999px;
		padding: 0.3rem 0.7rem;
		font-weight: 600;
	}
	.cert {
		font-size: 0.7rem;
		color: var(--brass);
		letter-spacing: 0.06em;
	}
	.facts {
		margin: 0;
	}
	.frow {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding: 0.6rem 0;
		border-bottom: 1px solid var(--line);
	}
	.frow dt {
		font-size: 0.78rem;
		color: var(--bone-dim);
		flex-shrink: 0;
	}
	.frow dd {
		margin: 0;
		font-size: 0.82rem;
		color: var(--bone);
		text-align: right;
	}
	.verify {
		font-size: 0.62rem;
		color: var(--bone-faint);
		margin-top: 1rem;
		line-height: 1.5;
	}
	.regside h2 {
		font-size: clamp(1.5rem, 3vw, 2.1rem);
		margin: 0 0 0.8rem;
	}
	.regside p {
		font-size: 0.95rem;
		line-height: 1.7;
	}
	.hl {
		color: var(--jade);
	}
	.contacts {
		display: flex;
		flex-direction: column;
		gap: 0.4rem;
		margin-top: 1.2rem;
		font-size: 0.74rem;
		color: var(--bone);
	}
	.cl {
		color: var(--brass);
		display: inline-block;
		width: 4.2rem;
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

	.charter {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.cgrid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}
	.ccard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.5rem;
		background: var(--ink-2);
	}
	.cnum {
		font-size: 1.6rem;
		color: var(--brass);
		opacity: 0.5;
	}
	.ccard h3 {
		font-size: 1.2rem;
		color: var(--bone);
		margin: 0.3rem 0 0.5rem;
	}
	.ccard p {
		font-size: 0.88rem;
		line-height: 1.6;
		margin: 0;
	}

	.platform {
		padding-block: 4.5rem;
		border-top: 1px solid var(--line);
	}
	.pgrid {
		display: grid;
		grid-template-columns: 1.2fr 1fr;
		gap: 2.5rem;
		align-items: center;
	}
	.platform h2 {
		font-size: clamp(1.6rem, 3vw, 2.2rem);
		margin: 0.5rem 0 0.8rem;
	}
	.platform p {
		font-size: 0.95rem;
		line-height: 1.7;
	}
	.pcta {
		display: flex;
		gap: 0.8rem;
		margin-top: 1.4rem;
		flex-wrap: wrap;
	}
	.teamcard {
		border: 1px solid var(--line-strong, var(--line));
		border-radius: var(--radius);
		background: var(--ink-2);
		padding: 1.4rem;
	}
	.tc-h {
		font-size: 0.64rem;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--brass);
		margin-bottom: 0.9rem;
	}
	.ph {
		font-size: 0.68rem;
		line-height: 1.5;
		color: var(--bone-faint);
		border: 1px dashed var(--line-strong, var(--line));
		border-radius: var(--radius);
		padding: 0.9rem;
		background: var(--ink-1);
	}
	.hiring {
		display: inline-block;
		margin-top: 1rem;
		font-size: 0.78rem;
		color: var(--jade);
	}
	.hiring:hover {
		color: var(--brass);
	}

	@media (max-width: 860px) {
		.reggrid,
		.cgrid,
		.pgrid {
			grid-template-columns: 1fr;
		}
		.frow dd {
			text-align: right;
		}
	}
</style>
