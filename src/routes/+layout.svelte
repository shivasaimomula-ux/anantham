<script lang="ts">
	import '../app.css';
	import { page } from '$app/state';
	import { DATASET_METRICS, fmtMetric } from '#lib/data/metrics';
	import ComputeStatus from '#lib/components/ComputeStatus.svelte';
	import { onNavigate, afterNavigate } from '$app/navigation';
	import { autoReveal } from '#lib/actions/reveal';
	import { orgJsonLd, ldScript } from '#lib/seo/site';
	import { siteOrigin } from '#lib/seo/origin';
	let { children } = $props();

	let menuOpen = $state(false);
	let scrolled = $state(false);
	let mainEl: HTMLElement | undefined = $state();

	// Smooth cross-fade between pages where the browser supports View Transitions.
	onNavigate((navigation) => {
		menuOpen = false;
		if (!document.startViewTransition) return;
		if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		return new Promise((resolve) => {
			document.startViewTransition(async () => {
				resolve();
				await navigation.complete;
			});
		});
	});

	// Marketing pages share one scroll-reveal language; the interactive tools are left alone
	// so live results never fade in late.
	const MARKETING = ['/', '/research', '/technology', '/company', '/careers', '/how-it-works'];
	let cleanup: (() => void) | undefined;
	afterNavigate(() => {
		cleanup?.();
		cleanup = undefined;
		if (mainEl && MARKETING.includes(page.url.pathname)) cleanup = autoReveal(mainEl);
	});

	const orgLd = $derived(ldScript(orgJsonLd(siteOrigin(page.url.origin))));

	const nav = [
		{ href: '/', label: 'Overview' },
		{ href: '/research', label: 'Research' },
		{ href: '/technology', label: 'Technology' },
		{ href: '/company', label: 'Company' },
		{ href: '/careers', label: 'Careers' },
		{ href: '/explore', label: 'Explore' }
	];
	const isActive = (href: string) =>
		href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href);
</script>

<svelte:head>
	{@html orgLd}
</svelte:head>

<svelte:window onscroll={() => (scrolled = window.scrollY > 8)} />
<svelte:body onkeydown={(e: KeyboardEvent) => e.key === 'Escape' && (menuOpen = false)} />

<div class="shell">
	<a class="skip" href="#main">Skip to content</a>
	<header class="nav" class:scrolled class:open={menuOpen}>
		<div class="wrap navrow">
			<a href="/" class="brand" aria-label="HERBENZO home">
				<img class="mark" src="/herbenzo-mark-72.png" alt="" width="36" height="36" />
				<span class="b2 display">HERBENZO</span>
			</a>

			<nav class="links" aria-label="Primary">
				{#each nav as n}
					<a
						href={n.href}
						class="link"
						class:active={isActive(n.href)}
						aria-current={isActive(n.href) ? 'page' : undefined}>{n.label}</a
					>
				{/each}
			</nav>

			<div class="navright">
				<a href="/explore" class="btn btn-ghost desk">Launch tool</a>
				<button
					class="burger"
					aria-label={menuOpen ? 'Close menu' : 'Open menu'}
					aria-expanded={menuOpen}
					aria-controls="mobile-menu"
					onclick={() => (menuOpen = !menuOpen)}
				>
					<span></span><span></span>
				</button>
			</div>
		</div>

		<nav id="mobile-menu" class="mobile" aria-label="Mobile" inert={!menuOpen}>
			<div class="wrap">
				{#each nav as n, i}
					<a
						href={n.href}
						class="mlink display"
						class:active={isActive(n.href)}
						style="--i:{i}"
						aria-current={isActive(n.href) ? 'page' : undefined}>{n.label}</a
					>
				{/each}
				<a href="/explore" class="btn btn-solid mcta" style="--i:{nav.length}">Launch the explorer →</a>
			</div>
		</nav>
	</header>

	<main id="main" bind:this={mainEl}>
		{@render children()}
	</main>

	<footer class="foot">
		<div class="wrap">
			<div class="footgrid">
				<div>
					<div class="brand">
						<img class="mark" src="/herbenzo-mark-72.png" alt="" width="32" height="32" loading="lazy" />
						<span class="b2 display">HERBENZO</span>
					</div>
					<p class="muted footblurb">
						Bringing modern drug discovery to natural products, resolving natural bio-actives
						into molecules, protein targets and formulations, computed on open scientific data with
						full provenance.
					</p>
				</div>
				<div class="footcol">
					<h4>Company</h4>
					<a href="/research">Research</a>
					<a href="/technology">Technology</a>
					<a href="/company">Company</a>
					<a href="/careers">Careers</a>
				</div>
				<div class="footcol">
					<h4>Platform</h4>
					<a href="/explore">Explore</a>
					<a href="/discover">Discover</a>
					<a href="/design">Design</a>
					<a href="/formulate">Formulation engine</a>
					<a href="/formula">Formula designer</a>
					<a href="/how-it-works">How it works</a>
				</div>
				<div class="footcol">
					<h4>Planned data coverage</h4>
					{#each DATASET_METRICS as m}
						<span><b>{fmtMetric(m.planned)}</b> {m.label.toLowerCase()}</span>
					{/each}
				</div>
			</div>
			<div class="footbase">
				<span class="muted"
					>© 2026 HERBENZO Ayurvedic and Herbal Private Limited · <a
						class="footlink"
						href="mailto:hello@herbenzo.com">hello@herbenzo.com</a
					></span
				>
				<span class="footmeta">
					<ComputeStatus />
					<span class="muted mono">herbenzo.com</span>
				</span>
			</div>
		</div>
	</footer>
</div>

<style>
	.shell {
		min-height: 100vh;
		display: flex;
		flex-direction: column;
	}
	main {
		flex: 1;
	}

	.nav {
		position: sticky;
		top: 0;
		z-index: 50;
		backdrop-filter: blur(12px) saturate(1.3);
		background: color-mix(in oklab, var(--ink) 86%, transparent);
		border-bottom: 1px solid transparent;
		transition:
			border-color var(--dur-2) var(--ease-out),
			box-shadow var(--dur-2) var(--ease-out),
			background var(--dur-2) var(--ease-out);
	}
	.nav.scrolled {
		border-bottom-color: var(--line);
		box-shadow: 0 8px 24px -18px rgba(18, 58, 40, 0.35);
	}
	.navrow {
		display: flex;
		align-items: center;
		justify-content: space-between;
		height: 4.2rem;
		gap: 1rem;
	}
	.brand {
		display: inline-flex;
		align-items: center;
		gap: 0.6rem;
	}
	.b2 {
		color: var(--bone);
		font-size: 1.32rem;
		font-weight: 700;
		letter-spacing: 0.08em;
	}
	.mark {
		flex-shrink: 0;
		width: 36px;
		height: 36px;
		object-fit: contain;
	}
	.foot .mark {
		width: 32px;
		height: 32px;
	}

	.links {
		display: flex;
		gap: 2rem;
		position: absolute;
		left: 50%;
		transform: translateX(-50%);
	}
	.link {
		position: relative;
		font-size: 0.72rem;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--bone-dim);
		padding: 0.3rem 0;
		transition: color var(--dur-1);
	}
	/* underline draws in from the left on hover, stays for the current page */
	.link::after {
		content: '';
		position: absolute;
		left: 0;
		right: 0;
		bottom: -1px;
		height: 1px;
		background: currentColor;
		transform: scaleX(0);
		transform-origin: left;
		transition: transform var(--dur-2) var(--ease-out);
	}
	.link:hover {
		color: var(--bone);
	}
	.link:hover::after,
	.link.active::after {
		transform: scaleX(1);
	}
	.link.active {
		color: var(--jade);
	}

	.burger {
		display: none;
		width: 2.6rem;
		height: 2.6rem;
		border: 1px solid var(--line-strong);
		border-radius: 999px;
		background: var(--ink-2);
		position: relative;
	}
	.burger span {
		position: absolute;
		left: 50%;
		width: 1.05rem;
		height: 1.5px;
		background: var(--bone);
		border-radius: 2px;
		transform: translateX(-50%);
		transition:
			transform var(--dur-2) var(--ease-out),
			top var(--dur-2) var(--ease-out);
	}
	.burger span:first-child {
		top: calc(50% - 3px);
	}
	.burger span:last-child {
		top: calc(50% + 3px);
	}
	.open .burger span:first-child {
		top: 50%;
		transform: translateX(-50%) rotate(45deg);
	}
	.open .burger span:last-child {
		top: 50%;
		transform: translateX(-50%) rotate(-45deg);
	}

	.mobile {
		display: none;
	}

	.navright {
		display: flex;
		align-items: center;
		gap: 1rem;
	}

	.foot {
		border-top: 1px solid var(--line);
		margin-top: 5rem;
		padding-block: 3rem 2rem;
		background: var(--ink-1);
	}
	.footgrid {
		display: grid;
		grid-template-columns: 1.6fr 1fr 1fr 1fr;
		gap: 2rem;
	}
	.footblurb {
		max-width: 26rem;
		font-size: 0.86rem;
		margin-top: 0.8rem;
	}
	.footcol {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}
	.footcol h4 {
		font-family: var(--font-mono);
		font-size: 0.64rem;
		letter-spacing: 0.18em;
		text-transform: uppercase;
		color: var(--brass);
		margin: 0 0 0.3rem;
		font-weight: 500;
	}
	.footcol a,
	.footcol span {
		font-size: 0.82rem;
		color: var(--bone-dim);
	}
	.footcol a:hover {
		color: var(--jade);
	}
	.footbase {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-top: 2.4rem;
		padding-top: 1.4rem;
		border-top: 1px solid var(--line);
		font-size: 0.72rem;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	.footlink {
		color: var(--bone-dim);
	}
	.footlink:hover {
		color: var(--jade);
	}
	.footmeta {
		display: inline-flex;
		align-items: center;
		gap: 1rem;
		flex-wrap: wrap;
	}

	@media (max-width: 820px) {
		.links {
			display: none;
		}
		.desk {
			display: none;
		}
		.burger {
			display: inline-block;
		}
		.mobile {
			display: block;
			position: absolute;
			top: 100%;
			left: 0;
			right: 0;
			height: calc(100dvh - 4.2rem);
			background: var(--ink);
			border-top: 1px solid var(--line);
			clip-path: inset(0 0 100% 0);
			transition: clip-path var(--dur-3) var(--ease-out);
		}
		.open .mobile {
			clip-path: inset(0 0 0 0);
		}
		.mobile .wrap {
			display: flex;
			flex-direction: column;
			padding-block: 1.6rem;
		}
		.mlink {
			font-size: 1.7rem;
			padding: 0.55rem 0;
			border-bottom: 1px solid var(--line);
			color: var(--bone);
			opacity: 0;
			transform: translateY(12px);
			transition:
				opacity var(--dur-2) var(--ease-out),
				transform var(--dur-2) var(--ease-out);
		}
		.mlink.active {
			color: var(--jade);
		}
		.mcta {
			margin-top: 1.6rem;
			align-self: flex-start;
			opacity: 0;
			transition: opacity var(--dur-2) var(--ease-out);
		}
		.open .mlink,
		.open .mcta {
			opacity: 1;
			transform: none;
			transition-delay: calc(120ms + var(--i) * 45ms);
		}
		.footgrid {
			grid-template-columns: 1fr;
			gap: 1.6rem;
		}
	}
</style>
