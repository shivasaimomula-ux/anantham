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
		{ h: 'Discovery', p: 'An AI/NLP platform that mines open scientific and literature corpora to map natural bio-actives to protein targets, disease biology and formulations.' },
		{ h: 'Formulation', p: 'Route-aware design of evidence-backed formulations for human health — nutraceutical, cosmeceutical and Indian traditional medicine lanes.' },
		{ h: 'Production & manufacturing', p: 'A vertically-integrated charter spanning plant- and animal-derived natural products for human consumption — from validated formulation to finished product.' }
	];
</script>

<svelte:head>
	<title>Company — HERBENZO</title>
	<meta
		name="description"
		content="HERBENZO Ayurvedic and Herbal Private Limited is a DPIIT-recognised AI & NLP deep-tech startup (DIPP242006) building an AI-native platform for natural bio-active discovery, formulation and production."
	/>
</svelte:head>

<section class="chero">
	<div class="wrap">
		<div class="eyebrow">Company</div>
		<h1 class="display">An AI &amp; deep-tech R&amp;D company<br /><em>with a natural-products charter</em></h1>
		<p class="lede muted">
			HERBENZO is building a science-driven natural-product innovation company. We connect
			India's traditional medicinal-plant knowledge with modern computational biology, AI and
			formulation sciences. Our aim is to identify promising botanical ingredients, evaluate the
			scientific and regulatory evidence, develop differentiated products, validate them with
			qualified research partners, and take suitable products to market.
		</p>
	</div>
</section>

<section class="reg">
	<div class="wrap reggrid">
		<div class="regcard">
			<div class="regtop mono">
				<span class="badge">DPIIT · Startup India</span>
				<span class="cert">Cert. {entity.dpipp}</span>
			</div>
			<dl class="facts">
				{#each facts as f}
					<div class="frow">
						<dt>{f.k}</dt>
						<dd>{f.v}</dd>
					</div>
				{/each}
			</dl>
			<p class="verify mono">Recognised as a startup working in the AI Industry and NLP sector · verifiable on the Startup India registry.</p>
		</div>
		<div class="regside">
			<h2 class="display">Registered, recognised, verifiable</h2>
			<p class="muted">
				Every legitimacy signal a reviewer checks is real and on record: an incorporated Indian
				private limited company, a government startup recognition in the <b class="hl">AI &amp; NLP</b>
				sector, a company domain, and a working domain email. No placeholders where it counts.
			</p>
			<div class="contacts mono">
				<span><span class="cl">Domain</span> {entity.domain}</span>
				<span><span class="cl">Contact</span> <a href="mailto:{entity.email}">{entity.email}</a></span>
			</div>
		</div>
	</div>
</section>

<section class="charter">
	<div class="wrap">
		<div class="shead">
			<span class="eyebrow">Charter</span>
			<h2 class="display">A broad spectrum, one AI backbone</h2>
			<p class="muted sub">The company's scope spans discovery through manufacturing of natural products for human consumption — unified by the AI/NLP platform at its core.</p>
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
	<div class="wrap pgrid">
		<div>
			<span class="eyebrow">The platform</span>
			<h2 class="display">Ananthsanjeevani — the discovery engine</h2>
			<p class="muted">
				Our AI/NLP platform computes, with full provenance, the path from natural sources to
				molecules, protein targets, disease associations and testable formulations, producing
				validated product dossiers.
			</p>
			<div class="pcta">
				<a href="/research" class="btn btn-solid">Read the research →</a>
				<a href="/explore" class="btn btn-ghost">Explore the platform</a>
			</div>
		</div>
		<div class="teamcard">
			<div class="tc-h mono">Founding team</div>
			<div class="ph mono">⟶ Add real founder &amp; advisor names + credentials here. For a DPIIT AI/NLP startup this is the top credibility signal reviewers weigh.</div>
			<a class="hiring" href="/careers">We're hiring — see careers →</a>
		</div>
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
