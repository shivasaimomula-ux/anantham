<script lang="ts">
	import { DATASET_METRICS, fmtMetric } from '#lib/data/metrics';
	import DiscoveryGraph from '#lib/components/DiscoveryGraph.svelte';

	// Reveal-on-scroll action. No-op (stays visible) if IntersectionObserver is unavailable.
	function reveal(node: HTMLElement, delay = 0) {
		if (typeof IntersectionObserver === 'undefined') {
			node.classList.add('in');
			return;
		}
		node.style.transitionDelay = `${delay}ms`;
		const io = new IntersectionObserver(
			(entries) => {
				for (const e of entries) {
					if (e.isIntersecting) {
						node.classList.add('in');
						io.unobserve(node);
					}
				}
			},
			{ threshold: 0.12, rootMargin: '0px 0px -8% 0px' }
		);
		io.observe(node);
		return { destroy: () => io.disconnect() };
	}

	const pipeline = [
		{ n: 'I', t: 'Source', d: 'Natural source (plant-derived today) — traditional knowledge across Ayurveda, TCM & Western herbalism', src: 'Botanical Index' },
		{ n: 'II', t: 'Compounds', d: 'Bioactive actives with live drug-likeness & structure', src: 'Chemical Registry' },
		{ n: 'III', t: 'Targets', d: 'Protein targets with measured binding evidence', src: 'Bioactivity Index · Protein Reference' },
		{ n: 'IV', t: 'Disease', d: 'Target–disease associations with evidence scores', src: 'Disease Association Index' }
	];
</script>

<svelte:head><title>HERBENZO — AI-Native Natural-Product Discovery</title></svelte:head>

<section class="hero">
	<div class="herobg" aria-hidden="true"></div>
	<div class="wrap herogrid">
		<div class="herocopy">
			<div class="eyebrow">AI-native R&amp;D platform · computational natural-product discovery</div>
			<h1 class="display">
				Natural evidence,<br />resolved by AI into<br /><em>validated molecular leads</em>
			</h1>
			<p class="lede muted">
				HERBENZO's AI/NLP engine reads the scientific record and maps natural bio-actives —
				plant-derived today, broader by design — to their molecules, protein targets, disease biology
				and formulations. Computed live, every claim traced to its source.
			</p>
			<div class="herocta">
				<a href="/explore" class="btn btn-solid">Launch the explorer →</a>
				<a href="/how-it-works" class="btn btn-ghost">How it works</a>
			</div>
			<div class="recog mono">
				<span class="rbadge">DPIIT recognised</span>
				<span>AI &amp; NLP sector</span>
				<span class="sep">·</span>
				<span>Incorporated 2025</span>
				<span class="sep">·</span>
				<span>Cert. DIPP242006</span>
			</div>
		</div>

		<div class="heroviz">
			<div class="vizcard">
				<div class="vizhead mono">
					<span class="pill"><span class="dot"></span> Live resolution</span>
					<span class="vizq">turmeric → lead</span>
				</div>
				<DiscoveryGraph />
				<div class="vizfoot mono">computed live · path traced end to end · nothing stored</div>
			</div>
		</div>
	</div>

	<div class="wrap herostrip mono">
		{#each DATASET_METRICS as m}
			<span class="hs"><b>{fmtMetric(m.planned)}</b> {m.label.toLowerCase()}</span>
		{/each}
	</div>
</section>

<section class="pipe">
	<div class="wrap">
		<div class="pipehead">
			<span class="eyebrow">The pipeline</span>
			<h2 class="display">Natural source → lead compound, traced end to end</h2>
		</div>
		<div class="steps">
			{#each pipeline as s, i}
				<div class="step reveal" use:reveal={i * 90}>
					<div class="snum display">{s.n}</div>
					<h3 class="display">{s.t}</h3>
					<p class="muted">{s.d}</p>
					<div class="ssrc mono">{s.src}</div>
					{#if i < pipeline.length - 1}<div class="arrow" aria-hidden="true">→</div>{/if}
				</div>
			{/each}
		</div>
	</div>
</section>

<section class="why">
	<div class="wrap whygrid">
		<div class="whytext reveal" use:reveal>
			<span class="eyebrow">Why it matters</span>
			<h2 class="display">Traditional use is pre-validated biology</h2>
			<p class="muted">
				A plant used for the same condition across Ayurveda, Traditional Chinese Medicine and Western
				herbalism is a convergence signal — independent human-scale experiments pointing at real
				pharmacology. HERBENZO turns that signal into structured, queryable evidence: the exact
				compounds, their drug-likeness, the proteins they bind, and the diseases those proteins drive.
			</p>
			<p class="muted">
				<b class="hl">Phase two</b> builds on this foundation — pairing each active (API) with
				functional excipients to design formulations predicted to outperform the traditional
				preparations they came from.
			</p>
			<a href="/explore" class="btn btn-ghost">See a live example →</a>
		</div>
		<div class="whycard reveal" use:reveal={120}>
			<div class="wc-h mono">example · turmeric</div>
			<div class="wc-row"><span>Active</span><b class="display">Curcumin</b></div>
			<div class="wc-row"><span>Drug-likeness (QED)</span><b class="mono">0.55</b></div>
			<div class="wc-row"><span>Protein targets</span><b class="mono">11</b></div>
			<div class="wc-row"><span>Top target</span><b class="mono">APP → Alzheimer's</b></div>
			<div class="wc-row"><span>Literature</span><b class="mono">4,212 papers</b></div>
			<div class="wc-foot mono">all values computed live · not stored</div>
		</div>
	</div>
</section>

<section class="data">
	<div class="wrap">
		<div class="pipehead">
			<span class="eyebrow">Dataset scale</span>
			<h2 class="display">A deep, integrated data layer behind every answer</h2>
		</div>
		<div class="srcgrid metricgrid">
			{#each DATASET_METRICS as m, i}
				<div class="srccard metriccard reveal" use:reveal={i * 90}>
					<div class="metricnum display">{fmtMetric(m.planned)}</div>
					<div class="srcname metriclabel">{m.label}</div>
					<div class="srcrole muted">{m.sub}</div>
					<div class="srclic mono">{m.current.toLocaleString()} curated · {fmtMetric(m.planned)} in development</div>
				</div>
			{/each}
		</div>
	</div>
</section>

<style>
	.hero {
		position: relative;
		padding-block: 4.5rem 0;
		overflow: hidden;
	}
	.herobg {
		position: absolute;
		inset: 0;
		z-index: 0;
		background-image:
			linear-gradient(to right, rgba(18, 58, 40, 0.035) 1px, transparent 1px),
			linear-gradient(to bottom, rgba(18, 58, 40, 0.035) 1px, transparent 1px);
		background-size: 46px 46px;
		mask-image: radial-gradient(60rem 40rem at 70% 20%, #000 20%, transparent 72%);
		-webkit-mask-image: radial-gradient(60rem 40rem at 70% 20%, #000 20%, transparent 72%);
		pointer-events: none;
	}
	.herogrid {
		position: relative;
		z-index: 1;
		display: grid;
		grid-template-columns: 1.05fr 1fr;
		gap: 3rem;
		align-items: center;
	}
	.herocopy {
		max-width: 34rem;
	}
	.hero h1 {
		font-size: clamp(2.3rem, 4.4vw, 3.9rem);
		line-height: 1.03;
		margin: 1.1rem 0 1.3rem;
		text-wrap: balance;
	}
	.hero h1 em {
		color: var(--jade);
		font-style: italic;
	}
	.lede {
		font-size: 1.05rem;
		line-height: 1.7;
		max-width: 34rem;
	}
	.herocta {
		display: flex;
		gap: 0.8rem;
		margin-top: 2rem;
		flex-wrap: wrap;
	}
	.recog {
		margin-top: 1.8rem;
		display: flex;
		gap: 0.6rem;
		align-items: center;
		flex-wrap: wrap;
		font-size: 0.66rem;
		letter-spacing: 0.04em;
		color: var(--bone-dim);
	}
	.recog .rbadge {
		color: #fff;
		background: var(--jade);
		border-radius: 999px;
		padding: 0.22rem 0.6rem;
		font-weight: 600;
		letter-spacing: 0.06em;
	}
	.recog .sep {
		color: var(--bone-faint);
	}

	/* hero visualisation card */
	.heroviz {
		position: relative;
	}
	.vizcard {
		border: 1px solid var(--line);
		border-radius: calc(var(--radius) + 4px);
		background: linear-gradient(170deg, #fff, var(--ink-1));
		box-shadow: var(--shadow-lg);
		padding: 1.1rem 1.1rem 0.9rem;
	}
	.vizhead {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 0.6rem;
		margin-bottom: 0.4rem;
	}
	.vizq {
		font-size: 0.64rem;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: var(--brass);
	}
	.vizfoot {
		font-size: 0.58rem;
		letter-spacing: 0.04em;
		color: var(--bone-faint);
		text-align: center;
		padding-top: 0.3rem;
	}
	.herostrip {
		position: relative;
		z-index: 1;
		display: flex;
		gap: 1.6rem;
		flex-wrap: wrap;
		margin-top: 3rem;
		padding-top: 1.4rem;
		border-top: 1px solid var(--line);
		font-size: 0.74rem;
		color: var(--bone-dim);
	}
	.herostrip b {
		color: var(--jade);
	}

	.pipe {
		padding-block: 3.5rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.pipehead {
		text-align: center;
		margin-bottom: 2.5rem;
	}
	.pipehead h2 {
		font-size: clamp(1.6rem, 3vw, 2.2rem);
		margin: 0.5rem 0 0;
	}
	.steps {
		display: grid;
		grid-template-columns: repeat(4, 1fr);
		gap: 1rem;
	}
	.step {
		position: relative;
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.4rem;
		background: var(--ink-2);
		box-shadow: var(--shadow-sm);
		transition:
			transform 0.2s,
			box-shadow 0.2s,
			border-color 0.2s;
	}
	.step:hover {
		transform: translateY(-3px);
		box-shadow: var(--shadow-md);
		border-color: var(--jade-line);
	}
	.snum {
		font-size: 1.6rem;
		color: var(--brass);
		opacity: 0.5;
	}
	.step h3 {
		margin: 0.3rem 0 0.5rem;
		font-size: 1.3rem;
		color: var(--bone);
	}
	.step p {
		font-size: 0.82rem;
		margin: 0 0 1rem;
		min-height: 3.6rem;
	}
	.ssrc {
		font-size: 0.62rem;
		letter-spacing: 0.06em;
		color: var(--jade);
		text-transform: uppercase;
	}
	.arrow {
		position: absolute;
		right: -0.75rem;
		top: 50%;
		transform: translateY(-50%);
		color: var(--brass);
		font-size: 1.1rem;
		z-index: 2;
	}

	.why {
		padding-block: 4.5rem;
	}
	.whygrid {
		display: grid;
		grid-template-columns: 1.3fr 1fr;
		gap: 2.5rem;
		align-items: center;
	}
	.whytext h2 {
		font-size: clamp(1.7rem, 3vw, 2.4rem);
		margin: 0.6rem 0 1rem;
	}
	.whytext p {
		font-size: 0.95rem;
		line-height: 1.7;
		margin: 0 0 1rem;
	}
	.hl {
		color: var(--jade);
	}
	.whytext .btn {
		margin-top: 0.6rem;
	}
	.whycard {
		border: 1px solid var(--line-strong);
		border-radius: var(--radius);
		background: linear-gradient(180deg, var(--ink-2), var(--ink-1));
		padding: 1.4rem;
		box-shadow: var(--shadow-md);
	}
	.wc-h {
		font-size: 0.64rem;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--brass);
		margin-bottom: 1rem;
	}
	.wc-row {
		display: flex;
		justify-content: space-between;
		align-items: baseline;
		gap: 1rem;
		padding: 0.6rem 0;
		border-bottom: 1px solid var(--line);
	}
	.wc-row span {
		font-size: 0.78rem;
		color: var(--bone-dim);
	}
	.wc-row b {
		color: var(--bone);
		font-size: 1.05rem;
	}
	.wc-foot {
		font-size: 0.6rem;
		color: var(--bone-faint);
		margin-top: 1rem;
	}

	.data {
		padding-block: 4rem;
		border-top: 1px solid var(--line);
		background: var(--ink-1);
	}
	.srcgrid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
		gap: 1rem;
	}
	.srccard {
		border: 1px solid var(--line);
		border-radius: var(--radius);
		padding: 1.1rem;
		background: var(--ink-2);
		transition: border-color 0.2s;
	}
	.srccard:hover {
		border-color: var(--jade-line);
	}
	.srcname {
		font-size: 1.15rem;
		color: var(--jade);
	}
	.srcrole {
		font-size: 0.8rem;
		margin: 0.25rem 0 0.6rem;
	}
	.srclic {
		font-size: 0.62rem;
		color: var(--brass);
		letter-spacing: 0.04em;
	}
	.metricgrid {
		grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
	}
	.metriccard {
		text-align: center;
		padding: 2rem 1.2rem;
	}
	.metricnum {
		font-size: clamp(2.6rem, 6vw, 3.6rem);
		line-height: 1;
		color: var(--jade);
	}
	.metriclabel {
		font-size: 1.1rem;
		color: var(--bone);
		margin-top: 0.5rem;
	}
	.metriccard .srcrole {
		margin: 0.3rem 0 0.7rem;
	}

	@media (max-width: 900px) {
		.herogrid {
			grid-template-columns: 1fr;
			gap: 2.2rem;
			text-align: center;
		}
		.herocopy,
		.lede {
			max-width: 40rem;
			margin-inline: auto;
		}
		.herocta,
		.recog {
			justify-content: center;
		}
		.heroviz {
			max-width: 30rem;
			margin-inline: auto;
			width: 100%;
		}
		.herostrip {
			justify-content: center;
		}
	}
	@media (max-width: 860px) {
		.steps {
			grid-template-columns: repeat(2, 1fr);
		}
		.arrow {
			display: none;
		}
		.whygrid {
			grid-template-columns: 1fr;
		}
	}
</style>
