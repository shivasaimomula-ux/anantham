<script lang="ts">
	import { onMount } from 'svelte';

	// variant: 'badge' (compact, footer) | 'panel' (fuller, with explanation)
	let { variant = 'badge' }: { variant?: 'badge' | 'panel' } = $props();

	type Status = {
		configured: boolean;
		ok: boolean;
		mode: 'heuristic' | 'service';
		tier?: string | null;
		version?: string | null;
		latencyMs?: number;
	};

	let s = $state<Status | null>(null);
	let done = $state(false);

	onMount(async () => {
		try {
			const r = await fetch('/api/compute-status');
			if (r.ok) s = await r.json();
		} catch {
			/* leave s null, we simply show nothing we can't verify */
		}
		done = true;
	});

	// Three honest states. "Heuristic mode" is not a failure, it's the app running on
	// its labeled local estimates. Only a configured-but-unreachable service is amber.
	const view = $derived.by(() => {
		if (!s) return null;
		if (!s.configured)
			return {
				tone: 'idle',
				label: 'Heuristic mode',
				title: 'No compute service configured, predictions use the app’s labeled local heuristics (estimate:ESOL).',
				detail: 'Predictions use the app’s labeled local heuristics (estimate:ESOL on exact RDKit descriptors). Connect the ml-service compute host to source them from the service.'
			};
		if (s.ok)
			return {
				tone: 'ok',
				label: 'Compute service connected',
				title: `ml-service reachable${s.tier ? ` · ${s.tier} image` : ''}${s.version ? ` · v${s.version}` : ''}${s.latencyMs != null ? ` · ${s.latencyMs} ms` : ''}`,
				detail: `ml-service reachable${s.tier ? ` · ${s.tier} image` : ''}${s.version ? ` · v${s.version}` : ''}${s.latencyMs != null ? ` · ${s.latencyMs} ms round-trip` : ''}. Solubility / ADMET predictions are sourced from the service.`
			};
		return {
			tone: 'warn',
			label: 'Compute service unreachable',
			title: 'ADMET_SERVICE_URL is set but /health did not respond (it may be cold-starting), the app is falling back to its labeled heuristics.',
			detail: 'ADMET_SERVICE_URL is set but /health did not respond (it may be cold-starting). The app is falling back to its labeled heuristics in the meantime.'
		};
	});
</script>

{#if variant === 'panel' && !view}
	<div class="cspanel cs-idle" aria-live="polite">
		<div class="csrow">
			<span class="csdot"></span>
			<span class="cslabel display">{done ? 'Status unavailable right now' : 'Checking the compute service…'}</span>
		</div>
		<p class="csdetail muted">
			{done
				? 'The live check did not answer. The app falls back to its labeled local heuristics when the service is not reachable.'
				: 'This check runs in your browser when the page loads.'}
		</p>
	</div>
{:else if done && view}
	{#if variant === 'panel'}
		<div class="cspanel cs-{view.tone}">
			<div class="csrow">
				<span class="csdot"></span>
				<span class="cslabel display">{view.label}</span>
			</div>
			<p class="csdetail muted">{view.detail}</p>
		</div>
	{:else}
		<span class="cs mono cs-{view.tone}" title={view.title}>
			<span class="csdot"></span>{view.label}
		</span>
	{/if}
{/if}

<style>
	/* shared dot tones */
	.csdot {
		width: 0.5rem;
		height: 0.5rem;
		border-radius: 50%;
		flex-shrink: 0;
		background: var(--bone-faint);
	}
	.cs-ok .csdot {
		background: var(--good);
		box-shadow: 0 0 0 3px color-mix(in srgb, var(--good) 22%, transparent);
	}
	.cs-warn .csdot {
		background: var(--warn);
		box-shadow: 0 0 0 3px color-mix(in srgb, var(--warn) 22%, transparent);
	}
	.cs-idle .csdot {
		background: var(--bone-faint);
	}

	/* badge variant */
	.cs {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		font-size: 0.68rem;
		color: var(--bone-dim);
		letter-spacing: 0.04em;
		cursor: default;
	}

	/* panel variant */
	.cspanel {
		border: 1px solid var(--line);
		border-radius: var(--radius, 12px);
		padding: 1rem 1.1rem;
		background: var(--ink-1);
	}
	.cspanel.cs-ok {
		border-color: color-mix(in srgb, var(--good) 45%, var(--line));
	}
	.cspanel.cs-warn {
		border-color: color-mix(in srgb, var(--warn) 45%, var(--line));
	}
	.csrow {
		display: inline-flex;
		align-items: center;
		gap: 0.55rem;
	}
	.cslabel {
		font-size: 0.95rem;
		color: var(--bone);
		font-weight: 600;
	}
	.csdetail {
		font-size: 0.8rem;
		line-height: 1.55;
		margin: 0.5rem 0 0;
	}
</style>
