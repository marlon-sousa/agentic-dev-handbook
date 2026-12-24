import assert from 'node:assert/strict';
import { test } from 'node:test';
import { sections, takeApart } from './handbook.ts';
import { resolveLink, sourceHref } from './links.ts';
import { render } from './render.ts';

test('a file is taken apart into its settings, its title and its text', () => {
	const text = '---\ndescription: What it is for.\n---\n\n# A `title`\n\nThe text.\n';
	assert.deepEqual(takeApart('handbook-a', 'a.md', text), {
		name: 'handbook-a',
		file: 'a.md',
		title: 'A title',
		body: '\nThe text.\n',
		settings: { description: 'What it is for.' },
	});
});

test('a file without front matter or without a title is refused by its name', () => {
	for (const text of ['# A title\n', '---\ndescription: a\n---\n\nThe text.\n']) {
		assert.throws(() => takeApart('handbook-a', 'a.md', text), /^Error: a\.md does not start/);
	}
});

test('sections keep their heading and their text, in order', () => {
	const { start, named } = sections('# Title\n\nStart.\n\n## One\n\n1\n\n### Inside\n\n## Two\n\n2\n');
	assert.equal(start, '# Title\n\nStart.\n\n');
	assert.deepEqual([...named], [
		['One', '## One\n\n1\n\n### Inside\n\n'],
		['Two', '## Two\n\n2\n'],
	]);
});

test('two sections with one name are refused, since one of them would be lost', () => {
	assert.throws(() => sections('# Title\n\n## One\n\n1\n\n## One\n\n2\n'), /two sections "One"/);
});

test('a link leads to the page of a file, or to the file on GitHub', () => {
	const links = {
		'CHANGELOG.md#v010': '/agentic-dev-handbook/changelog/#v010',
		'CONTRIBUTING.md': sourceHref('CONTRIBUTING.md'),
		'#here': '#here',
		'https://example.com/a#b': 'https://example.com/a#b',
	};
	for (const [url, target] of Object.entries(links)) assert.equal(resolveLink(url, 'README.md'), target);
	assert.equal(resolveLink('../b.md#c', 'agents/docs/a.md'), sourceHref('agents/b.md#c'));
	assert.throws(() => resolveLink('../a.md', 'README.md'), /leaves the repository/);
});

test('headings go down with the text, and their names stay apart', async () => {
	const html = await render('## One\n', { from: 'a.md', deeper: 2, prefix: 'handbook-a-' });
	assert.equal(html, '<h4 id="handbook-a-one">One</h4>');
});

test('text that HTML would hide is refused, except as code', async () => {
	await assert.rejects(render('Run it as <branch> now.\n', { from: 'a.md' }), /^Error: a\.md: "<branch>" would not be shown/);
	for (const lost of ['<!-- x --> Important.\n', '<!-- x --> Important. <!-- y -->\n']) {
		await assert.rejects(render(lost, { from: 'a.md' }), /would not be shown/, lost);
	}
	assert.equal(await render('<!-- over\n\ntwo lines -->\n', { from: 'a.md' }), '');
	assert.equal(await render('Run `<branch>`.\n', { from: 'a.md' }), '<p>Run <code>&#x3C;branch></code>.</p>');
});

test('every block of code has a name, and a keyboard can reach it, whatever its language', async () => {
	for (const language of ['', 'sh', 'rust', 'a-language-nobody-knows']) {
		const html = await render(`\`\`\`${language}\ncode\n\`\`\`\n`, { from: 'a.md' });
		assert.match(html, /<pre [^>]*tabindex="0"[^>]*aria-label="Code, block 1"/, language);
	}
});
