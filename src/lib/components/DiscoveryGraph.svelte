<script lang="ts">
	// Signature motif: the live discovery pipeline rendered as a graph.
	// Source → Compounds → Targets → Disease, with the resolved path
	// (turmeric → curcumin → APP → Alzheimer's) shown as flowing current.
	// Pure SVG + CSS; honours prefers-reduced-motion via app.css.

	type N = { id: string; x: number; y: number; r: number; label?: string; hot?: boolean; lane: string };

	const nodes: N[] = [
		{ id: 'S1', x: 60, y: 230, r: 20, label: 'Turmeric', hot: true, lane: 'source' },
		{ id: 'C1', x: 205, y: 96, r: 15, label: 'Curcumin', hot: true, lane: 'cpd' },
		{ id: 'C2', x: 205, y: 230, r: 11, label: 'Demethoxycurcumin', lane: 'cpd' },
		{ id: 'C3', x: 205, y: 360, r: 11, label: 'Bisdemethoxycurcumin', lane: 'cpd' },
		{ id: 'T1', x: 350, y: 96, r: 15, label: 'APP', hot: true, lane: 'tgt' },
		{ id: 'T2', x: 350, y: 236, r: 11, label: 'MAO-B', lane: 'tgt' },
		{ id: 'T3', x: 350, y: 360, r: 11, label: 'AKR1B1', lane: 'tgt' },
		{ id: 'D1', x: 476, y: 96, r: 16, label: "Alzheimer's", hot: true, lane: 'dis' },
		{ id: 'D2', x: 476, y: 300, r: 12, label: 'Inflammation', lane: 'dis' }
	];

	const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));

	const edges: { a: string; b: string; hot?: boolean }[] = [
		{ a: 'S1', b: 'C1', hot: true },
		{ a: 'S1', b: 'C2' },
		{ a: 'S1', b: 'C3' },
		{ a: 'C1', b: 'T1', hot: true },
		{ a: 'C1', b: 'T2' },
		{ a: 'C2', b: 'T2' },
		{ a: 'C2', b: 'T3' },
		{ a: 'C3', b: 'T3' },
		{ a: 'T1', b: 'D1', hot: true },
		{ a: 'T2', b: 'D1' },
		{ a: 'T2', b: 'D2' },
		{ a: 'T3', b: 'D2' }
	];

	// Smooth cubic between two nodes (horizontal ease).
	function path(a: N, b: N): string {
		const mx = (a.x + b.x) / 2;
		return `M ${a.x} ${a.y} C ${mx} ${a.y}, ${mx} ${b.y}, ${b.x} ${b.y}`;
	}

	const lanes = [
		{ x: 60, t: 'Source' },
		{ x: 205, t: 'Compounds' },
		{ x: 350, t: 'Targets' },
		{ x: 476, t: 'Disease' }
	];
</script>

<div class="graphwrap" role="img" aria-label="Live discovery pipeline: turmeric resolves to curcumin, to the APP protein target, to Alzheimer's disease.">
	<svg viewBox="0 0 536 440" preserveAspectRatio="xMidYMid meet">
		<defs>
			<radialGradient id="glow" cx="50%" cy="50%" r="50%">
				<stop offset="0%" stop-color="var(--jade)" stop-opacity="0.22" />
				<stop offset="100%" stop-color="var(--jade)" stop-opacity="0" />
			</radialGradient>
		</defs>

		<!-- ambient glow behind the resolved path -->
		<ellipse cx="268" cy="96" rx="250" ry="70" fill="url(#glow)" />

		<!-- edges -->
		<g class="edges" fill="none">
			{#each edges as e}
				<path
					d={path(byId[e.a], byId[e.b])}
					class="edge"
					class:hot={e.hot}
				/>
			{/each}
			<!-- flowing current on the resolved path -->
			{#each edges.filter((e) => e.hot) as e, i}
				<path d={path(byId[e.a], byId[e.b])} class="flow" style="animation-delay:{i * 0.5}s" />
			{/each}
		</g>

		<!-- nodes -->
		<g class="nodes">
			{#each nodes as n}
				{#if n.hot}
					<circle cx={n.x} cy={n.y} r={n.r} class="halo" />
				{/if}
				<circle cx={n.x} cy={n.y} r={n.r} class="node" class:hot={n.hot} />
				{#if n.label}
					<text
						x={n.x}
						y={n.lane === 'source' ? n.y + n.r + 16 : n.y - n.r - 8}
						class="nlabel"
						class:hot={n.hot}
						text-anchor="middle">{n.label}</text
					>
				{/if}
			{/each}
		</g>

		<!-- lane captions -->
		<g class="lanecaps">
			{#each lanes as l}
				<text x={l.x} y={428} text-anchor="middle" class="lanecap">{l.t}</text>
			{/each}
		</g>
	</svg>
</div>

<style>
	.graphwrap {
		width: 100%;
		aspect-ratio: 536 / 440;
	}
	svg {
		width: 100%;
		height: 100%;
		overflow: visible;
	}

	.edge {
		stroke: var(--line-strong);
		stroke-width: 1;
		opacity: 0.55;
	}
	.edge.hot {
		stroke: var(--jade-line);
		stroke-width: 1.4;
		opacity: 1;
	}
	.flow {
		stroke: var(--jade);
		stroke-width: 2;
		stroke-linecap: round;
		stroke-dasharray: 5 150;
		filter: drop-shadow(0 0 3px rgba(31, 145, 80, 0.5));
		animation: flow 2.6s linear infinite;
	}
	@keyframes flow {
		from {
			stroke-dashoffset: 155;
		}
		to {
			stroke-dashoffset: 0;
		}
	}

	.node {
		fill: var(--ink-2);
		stroke: var(--line-strong);
		stroke-width: 1.4;
	}
	.node.hot {
		stroke: var(--jade);
		stroke-width: 2;
		fill: #fff;
	}
	.halo {
		fill: none;
		stroke: var(--jade);
		stroke-width: 1.5;
		opacity: 0;
		transform-origin: center;
		transform-box: fill-box;
		animation: halo 2.8s ease-out infinite;
	}
	.nodes g:nth-child(2) .halo {
		animation-delay: 0.4s;
	}
	@keyframes halo {
		0% {
			transform: scale(1);
			opacity: 0.5;
		}
		70% {
			transform: scale(2.1);
			opacity: 0;
		}
		100% {
			opacity: 0;
		}
	}

	.nlabel {
		font-family: var(--font-mono);
		font-size: 10.5px;
		fill: var(--bone-dim);
		letter-spacing: 0.01em;
	}
	.nlabel.hot {
		font-size: 12px;
		fill: var(--bone);
		font-weight: 500;
	}
	.lanecap {
		font-family: var(--font-mono);
		font-size: 10.5px;
		letter-spacing: 0.16em;
		text-transform: uppercase;
		fill: var(--brass);
	}
</style>
