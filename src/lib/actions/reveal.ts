// Scroll-reveal action. Adds `.in` once the element enters the viewport.
// Content is only hidden when <html> has the `js` class (set in app.html), so
// crawlers, no-JS visitors and reduced-motion users always see everything.
export function reveal(node: HTMLElement, delay = 0) {
	node.classList.add('reveal');
	if (typeof IntersectionObserver === 'undefined') {
		node.classList.add('in');
		return;
	}
	if (delay) node.style.transitionDelay = `${delay}ms`;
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

/**
 * Apply reveal to the direct content blocks of every section below the hero,
 * staggering siblings. Used by the layout on marketing pages so each page gets
 * the same motion language without per-component wiring. Returns a cleanup.
 */
export function autoReveal(root: HTMLElement): () => void {
	if (typeof IntersectionObserver === 'undefined') return () => {};
	const sections = Array.from(root.querySelectorAll<HTMLElement>(':scope > section')).slice(1);
	const targets: HTMLElement[] = [];
	for (const s of sections) {
		const wrap = s.querySelector<HTMLElement>(':scope > .wrap') ?? s;
		const blocks = Array.from(wrap.children) as HTMLElement[];
		for (const b of blocks) {
			if (b.classList.contains('reveal')) continue;
			// Grids and lists reveal item by item for a gentle cascade.
			const kids = Array.from(b.children) as HTMLElement[];
			const isGroup = kids.length >= 3 && kids.length <= 12 && getComputedStyle(b).display.includes('grid');
			if (isGroup) kids.forEach((k, i) => targets.push(withDelay(k, i * 70)));
			else targets.push(withDelay(b, 0));
		}
	}
	const io = new IntersectionObserver(
		(entries) => {
			for (const e of entries) {
				if (e.isIntersecting) {
					(e.target as HTMLElement).classList.add('in');
					io.unobserve(e.target);
				}
			}
		},
		{ threshold: 0.1, rootMargin: '0px 0px -6% 0px' }
	);
	for (const t of targets) {
		t.classList.add('reveal');
		io.observe(t);
	}
	return () => io.disconnect();
}

function withDelay(el: HTMLElement, ms: number) {
	if (ms) el.style.transitionDelay = `${ms}ms`;
	return el;
}
