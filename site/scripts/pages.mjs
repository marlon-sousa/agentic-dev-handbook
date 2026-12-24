import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { areas } from '../src/lib/handbook.ts';
import { base } from '../site.config.mjs';
import { DIST, fileFor, findPages } from './dist.mjs';

const problems = [];
const all = areas();
const expected = [
	`${base}/`,
	`${base}/rules/`,
	`${base}/skills/`,
	`${base}/installing/`,
	`${base}/changelog/`,
	...all.flatMap((area) => [...area.skills, ...area.agents]).map((item) => `${base}/skills/${item.name}/`),
];

const built = await findPages();
for (const page of expected) {
	if (!built.includes(page)) problems.push(`${page} was not built.`);
}

const pages = new Map(
	[...built.map((page) => [page, fileFor(page)]), [`${base}/404.html`, join(DIST, '404.html')]].map(([page, file]) => [
		page,
		readFileSync(file, 'utf8'),
	]),
);
const idsOf = (html) => [...html.matchAll(/\sid="([^"]+)"/g)].map(([, id]) => id);

const rules = idsOf(pages.get(`${base}/rules/`) ?? '');
for (const { name } of all.flatMap((area) => area.rules)) {
	if (!rules.includes(name)) problems.push(`The rule ${name} is not on the page of rules.`);
}

let links = 0;
for (const [page, html] of pages) {
	const headings = [...html.matchAll(/<h([1-6])[\s>]/g)].map(([, level]) => Number(level));
	if (headings.filter((level) => level === 1).length !== 1) problems.push(`${page} does not have one level 1 heading.`);
	if (headings.some((level, index) => level > (headings[index - 1] ?? 0) + 1)) {
		problems.push(`${page} skips a level of heading.`);
	}
	for (const id of new Set(idsOf(html).filter((id, index, ids) => ids.indexOf(id) !== index))) {
		problems.push(`${page} uses the id "${id}" more than once.`);
	}
	for (const [, url] of html.matchAll(/\s(?:href|src)="([^"]*)"/g)) {
		if (/^[a-z][a-z0-9+.-]*:/i.test(url)) continue;
		links += 1;
		const [path, fragment] = url.split('#');
		const target = path === '' ? page : path;
		const file = fileFor(target);
		if (!file || !existsSync(file)) {
			problems.push(`${page} links to ${url}, which was not built.`);
		} else if (fragment && !idsOf(readFileSync(file, 'utf8')).includes(fragment)) {
			problems.push(`${page} links to ${url}, and there is no "${fragment}" there.`);
		}
	}
}

if (problems.length > 0) {
	console.error(`\n${problems.length} problem(s) with the built pages:\n`);
	for (const problem of problems) console.error(`  ${problem}`);
	process.exit(1);
}
console.log(`\nAll ${expected.length} expected pages were built, every rule is shown, and all ${links} internal links resolve.`);
