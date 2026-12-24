import { globSync, readFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { parse } from 'yaml';
import { root } from '../../site.config.mjs';

/** A file of an area, taken apart. */
export interface Document {
	/** The name it is installed under, such as `handbook-asking`. */
	name: string;
	/** Its path in the repository. */
	file: string;
	title: string;
	/** Its text, without its front matter and its title. */
	body: string;
	/** Its front matter. */
	settings: Record<string, unknown>;
}

export interface Area {
	name: string;
	description: string;
	rules: Document[];
	skills: Document[];
	agents: Document[];
}

export const read = (file: string) => readFileSync(join(root, file), 'utf8').replaceAll('\r\n', '\n');

/** Takes a Markdown file with front matter and a title apart. */
export function takeApart(name: string, file: string, text: string): Document {
	const found = /^---\n(.*?)\n---\n\s*# ([^\n]+)\n(.*)$/s.exec(text);
	if (!found) throw new Error(`${file} does not start with front matter and a title.`);
	const [, settings, title, body] = found;
	return { name, file, title: title.replaceAll('`', ''), body, settings: parse(settings) };
}

/** The sections of a Markdown text: what comes before the first `##`, and each `##` by its name. */
export function sections(text: string): { start: string; named: Map<string, string> } {
	const [start, ...rest] = text.split(/^(?=## )/m);
	const named = new Map<string, string>();
	for (const part of rest) {
		const name = part.slice(3, part.indexOf('\n')).trim();
		if (named.has(name)) throw new Error(`A text has two sections "${name}", and only one of them would be shown.`);
		named.set(name, part);
	}
	return { start, named };
}

const files = (pattern: string) =>
	globSync(pattern, { cwd: root, exclude: (name) => String(name).includes('node_modules') })
		.map((file) => file.replaceAll('\\', '/'))
		.sort();

const documents = (pattern: string, nameOf: (file: string) => string) =>
	files(pattern).map((file) => takeApart(nameOf(file), file, read(file)));

/** Every area of the handbook, by name. */
export function areas(): Area[] {
	return files('**/apm.yml').map((manifest) => {
		const name = dirname(manifest);
		return {
			name,
			description: parse(read(manifest)).description,
			rules: documents(`${name}/.apm/instructions/*.instructions.md`, (file) => basename(file, '.instructions.md')),
			skills: documents(`${name}/.apm/skills/*/SKILL.md`, (file) => basename(dirname(file))),
			agents: documents(`${name}/.apm/agents/*.agent.md`, (file) => basename(file, '.agent.md')),
		};
	});
}
