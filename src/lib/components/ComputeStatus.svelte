<script lang="ts">
	import { onMount } from 'svelte';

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
			/* leave s null — we simply show nothing we can't verify */
		}
		done = true;
	});

	// Three honest states. "Heuristic mode" is not a failure — it's the app running on
	// its labeled local estimates. Only a configured-but-unreachable service is amber.
	const view = $derived.by(() => {
		if (!s) return null;
		if (!s.configured) return { tone: 'idle', label: 'Heuristic mode', title: 'No compute service configured — predictions use the app’s labeled local heuristics (estimate:ESOL).' };
		if (s.ok)
			return {
				tone: 'ok',
				label: 'Compute service connected',
				title: `ml-service reachable${s.tier ? ` · ${s.tier} image` : ''}${s.version ? ` · v${s.version}` : ''}${s.latencyMs != null ? ` · ${s.latencyMs} ms` : ''}`
			};
		return { tone: 'warn', label: 'Compute service unreachable', title: 'ADMET_SERVICE_URL is set but /health did not respond (it may be cold-starting) — the app is falling back to its labeled heuristics.' };
	});
</script>

{#if done && view}
	<span class="cs mono cs-{view.tone}" title={view.title}>
		<span class="csdot"></span>{view.label}
	</span>
{/if}

<style>
	.cs {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		font-size: 0.68rem;
		color: var(--bone-dim);
		letter-spacing: 0.04em;
		cursor: default;
	}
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
</style>
