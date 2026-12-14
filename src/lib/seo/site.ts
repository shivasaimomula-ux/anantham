// Single source of truth for page metadata, used by <Seo /> and by /sitemap.xml.
//
// Google's guidance (helpful, people-first content; unique titles; descriptive
// snippets): every indexable page gets its own title (kept under ~60 characters)
// and a description written for a person deciding whether to click (~150 characters).
// Add a page here when you add a route, and it is picked up by the sitemap too.

export const SITE = {
	name: 'HERBENZO',
	legalName: 'HERBENZO Ayurvedic and Herbal Private Limited',
	tagline: 'AI-native natural-product discovery',
	email: 'hello@herbenzo.com',
	foundingDate: '2025',
	locale: 'en_IN',
	logo: '/herbenzo-mark-512.png',
	ogImage: '/og-image.png',
	ogImageAlt: 'HERBENZO: natural evidence, resolved by AI into validated molecular leads',
	themeColor: '#123a28',
	founders: [
		{ name: 'Shiva Sai Momula', jobTitle: 'Founder & CEO' },
		{ name: 'Sampath Momula', jobTitle: 'Co-Founder & Chief Medical Officer' }
	]
} as const;

export type PageMeta = {
	title: string;
	description: string;
	/** Breadcrumb label; omitted for the home page. */
	crumb?: string;
	/** Sitemap priority hint (0..1). */
	priority?: number;
	changefreq?: 'daily' | 'weekly' | 'monthly';
};

export const PAGES: Record<string, PageMeta> = {
	'/': {
		title: 'HERBENZO | AI-Native Natural-Product Discovery',
		description:
			'HERBENZO maps medicinal plants to their bioactive compounds, protein targets, disease biology and formulations, with every claim traced to a public scientific source.',
		priority: 1,
		changefreq: 'weekly'
	},
	'/research': {
		title: 'Research: Drug Discovery for Natural Products | HERBENZO',
		description:
			'How HERBENZO turns traditional-medicine knowledge into testable molecular hypotheses: the method, the validation approach and the open data behind it.',
		crumb: 'Research',
		priority: 0.8,
		changefreq: 'monthly'
	},
	'/technology': {
		title: 'Technology: NLP, Cheminformatics & Modeling | HERBENZO',
		description:
			'The stack behind HERBENZO: literature mining, in-browser cheminformatics, live data integration and structure-based modeling, applied to natural products.',
		crumb: 'Technology',
		priority: 0.8,
		changefreq: 'monthly'
	},
	'/company': {
		title: 'About HERBENZO | Team & Company',
		description:
			'Meet the team behind HERBENZO, a DPIIT-recognised Indian startup bringing modern drug-discovery methods to Ayurvedic and natural-product science.',
		crumb: 'Company',
		priority: 0.7,
		changefreq: 'monthly'
	},
	'/careers': {
		title: 'Careers at HERBENZO | AI, Cheminformatics & Ayurveda',
		description:
			'Work on AI, cheminformatics, formulation science and clinical evidence review at HERBENZO. See the areas we hire in and how to apply.',
		crumb: 'Careers',
		priority: 0.6,
		changefreq: 'monthly'
	},
	'/explore': {
		title: 'Explore a Medicinal Plant: Compounds to Targets | HERBENZO',
		description:
			'Pick a medicinal plant and trace it live to its bioactive compounds, drug-likeness, protein targets and the diseases those targets drive.',
		crumb: 'Explore',
		priority: 0.9,
		changefreq: 'weekly'
	},
	'/discover': {
		title: 'Discover Herbs by Protein Target or Disease | HERBENZO',
		description:
			'Search backwards from a protein, disease or compound to the herbs that engage it, and see where Ayurveda, TCM and Western herbalism converge.',
		crumb: 'Discover',
		priority: 0.8,
		changefreq: 'weekly'
	},
	'/design': {
		title: 'Goal-First Product Design with Evidence | HERBENZO',
		description:
			"Start from a product goal and a plant, measure the plant's actives against the goal's protein targets, and get a reasoning chain you can defend.",
		crumb: 'Design',
		priority: 0.7,
		changefreq: 'weekly'
	},
	'/formulate': {
		title: 'Formulation Engine: Actives & Excipients | HERBENZO',
		description:
			'See why a plain active underperforms, then pair it with functional excipients grounded in FDA usage data and the literature to design a better preparation.',
		crumb: 'Formulation engine',
		priority: 0.7,
		changefreq: 'weekly'
	},
	'/formula': {
		title: 'Multi-Active Formula Designer | HERBENZO',
		description:
			'Combine several actives, check whether their targets complement or overlap, see pathway coverage, and find one excipient system for the whole formula.',
		crumb: 'Formula designer',
		priority: 0.7,
		changefreq: 'weekly'
	},
	'/how-it-works': {
		title: 'How HERBENZO Works: Every Value From a Primary Source',
		description:
			'How a single plant query fans out across public chemistry, protein, disease and literature databases and comes back as one evidence-linked profile.',
		crumb: 'How it works',
		priority: 0.7,
		changefreq: 'monthly'
	}
};

/** Absolute URL for a path, on the given origin. */
export function abs(origin: string, path: string): string {
	return new URL(path, origin.endsWith('/') ? origin : origin + '/').href;
}

/** Organization + WebSite structured data, rendered once in the root layout. */
export function orgJsonLd(origin: string) {
	return {
		'@context': 'https://schema.org',
		'@graph': [
			{
				'@type': 'Organization',
				'@id': abs(origin, '/#organization'),
				name: SITE.name,
				legalName: SITE.legalName,
				url: abs(origin, '/'),
				logo: abs(origin, SITE.logo),
				email: SITE.email,
				foundingDate: SITE.foundingDate,
				founder: SITE.founders.map((f) => ({ '@type': 'Person', name: f.name, jobTitle: f.jobTitle }))
			},
			{
				'@type': 'WebSite',
				'@id': abs(origin, '/#website'),
				name: SITE.name,
				url: abs(origin, '/'),
				inLanguage: 'en',
				publisher: { '@id': abs(origin, '/#organization') }
			}
		]
	};
}

/** Breadcrumb structured data for a subpage. */
export function breadcrumbJsonLd(origin: string, path: string, label: string) {
	return {
		'@context': 'https://schema.org',
		'@type': 'BreadcrumbList',
		itemListElement: [
			{ '@type': 'ListItem', position: 1, name: 'Home', item: abs(origin, '/') },
			{ '@type': 'ListItem', position: 2, name: label, item: abs(origin, path) }
		]
	};
}

/** Serialise JSON-LD safely for inline <script> (no `</script>` breakout). */
export function ldScript(data: unknown): string {
	const json = JSON.stringify(data).replace(/</g, '\\u003c');
	return `<script type="application/ld+json">${json}</` + `script>`;
}
