<script lang="ts">
	import { page } from '$app/state';
	import { PAGES, SITE, abs, breadcrumbJsonLd, ldScript } from '#lib/seo/site';
	import { siteOrigin } from '#lib/seo/origin';

	// Per-page metadata. Defaults come from PAGES (src/lib/seo/site.ts) for the current path.
	let {
		path = page.url.pathname,
		title,
		description,
		noindex = false
	}: { path?: string; title?: string; description?: string; noindex?: boolean } = $props();

	const meta = $derived(PAGES[path]);
	const t = $derived(title ?? meta?.title ?? SITE.name);
	const d = $derived(description ?? meta?.description ?? '');
	const origin = $derived(siteOrigin(page.url.origin));
	const canonical = $derived(abs(origin, path));
	const image = $derived(abs(origin, SITE.ogImage));
	const crumbs = $derived(meta?.crumb ? ldScript(breadcrumbJsonLd(origin, path, meta.crumb)) : '');
</script>

<svelte:head>
	<title>{t}</title>
	{#if d}<meta name="description" content={d} />{/if}
	<link rel="canonical" href={canonical} />
	<meta
		name="robots"
		content={noindex ? 'noindex, follow' : 'index, follow, max-image-preview:large, max-snippet:-1'}
	/>

	<meta property="og:type" content="website" />
	<meta property="og:site_name" content={SITE.name} />
	<meta property="og:locale" content={SITE.locale} />
	<meta property="og:title" content={t} />
	{#if d}<meta property="og:description" content={d} />{/if}
	<meta property="og:url" content={canonical} />
	<meta property="og:image" content={image} />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta property="og:image:alt" content={SITE.ogImageAlt} />

	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content={t} />
	{#if d}<meta name="twitter:description" content={d} />{/if}
	<meta name="twitter:image" content={image} />

	{#if crumbs}{@html crumbs}{/if}
</svelte:head>
