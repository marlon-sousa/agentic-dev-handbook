import { posix } from 'node:path';
import { base, repository, version } from '../../site.config.mjs';

/** The files that have a page of their own on the site. */
const PAGES: Record<string, string> = {
	'README.md': `${base}/`,
	'CHANGELOG.md': `${base}/changelog/`,
};

/** Where a file of the repository is on GitHub, at the release the site shows. */
export const sourceHref = (file: string) => `${repository}/blob/${version ?? 'main'}/${file}`;

/** Where a link written in a file of the repository leads on the site. */
export function resolveLink(url: string, from: string): string {
	if (/^([a-z][a-z0-9+.-]*:|#|\/)/i.test(url)) return url;
	const [path, fragment] = url.split('#');
	const target = posix.join(posix.dirname(from), path);
	if (target.startsWith('..')) throw new Error(`${from}: the link "${url}" leaves the repository.`);
	return (PAGES[target] ?? sourceHref(target)) + (fragment ? `#${fragment}` : '');
}
