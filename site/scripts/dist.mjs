import { readdir } from 'node:fs/promises';
import { join, relative } from 'node:path';
import { base } from '../site.config.mjs';

export const DIST = join(process.cwd(), 'dist');

/** The address of every built page, the 404 page aside. */
export async function findPages(dir = DIST) {
	const pages = [];
	for (const entry of await readdir(dir, { withFileTypes: true })) {
		const full = join(dir, entry.name);
		if (entry.isDirectory()) {
			if (entry.name === '_astro') continue;
			pages.push(...(await findPages(full)));
		} else if (entry.name === 'index.html') {
			const path = relative(DIST, dir).split('\\').join('/');
			pages.push(path === '' ? `${base}/` : `${base}/${path}/`);
		}
	}
	return pages.sort();
}

/** The built file an address of the site leads to, or undefined outside the site. */
export function fileFor(path) {
	if (path !== base && !path.startsWith(`${base}/`)) return undefined;
	const inside = decodeURIComponent(path.slice(base.length)) || '/';
	return inside.endsWith('/') ? join(DIST, inside, 'index.html') : join(DIST, inside);
}
