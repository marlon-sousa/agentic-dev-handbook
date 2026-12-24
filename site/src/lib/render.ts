import rehypeShiki from '@shikijs/rehype';
import type { Root as HtmlRoot } from 'hast';
import type { Root } from 'mdast';
import rehypeSlug from 'rehype-slug';
import rehypeStringify from 'rehype-stringify';
import remarkGfm from 'remark-gfm';
import remarkParse from 'remark-parse';
import remarkRehype from 'remark-rehype';
import { unified } from 'unified';
import { visit } from 'unist-util-visit';
import { resolveLink } from './links.ts';

export interface Options {
	/** The file the text comes from, which its links are relative to. */
	from: string;
	/** How many levels its headings go down, to sit under a heading of the page. */
	deeper?: number;
	/** What the names of its headings start with, when a page holds several texts. */
	prefix?: string;
}

function remarkForPage({ from, deeper = 0 }: Options) {
	return (tree: Root) => {
		visit(tree, (node) => {
			if (node.type === 'html' && node.value.replace(/<!--.*?-->/gs, '').trim()) {
				throw new Error(`${from}: "${node.value}" would not be shown, because it is read as HTML. Write it as code, or on a line apart from the comment.`);
			}
			if (node.type === 'link' || node.type === 'definition') node.url = resolveLink(node.url, from);
			if (node.type === 'heading') node.depth = Math.min(node.depth + deeper, 6) as typeof node.depth;
		});
	};
}

/** Names every block of code, which a keyboard can reach to scroll it. */
function rehypeNamedCode() {
	return (tree: HtmlRoot) => {
		let count = 0;
		visit(tree, 'element', (node) => {
			if (node.tagName !== 'pre') return;
			count += 1;
			node.properties.role = 'group';
			node.properties.ariaLabel = `Code, block ${count}`;
		});
	};
}

export async function render(markdown: string, options: Options): Promise<string> {
	const html = await unified()
		.use(remarkParse)
		.use(remarkGfm)
		.use(remarkForPage, options)
		.use(remarkRehype)
		.use(rehypeShiki, {
			themes: { light: 'github-light-default', dark: 'github-dark-default' },
			defaultColor: 'light',
			langs: ['json', 'markdown', 'rust', 'sh', 'toml', 'typescript', 'yaml'],
			defaultLanguage: 'text',
			fallbackLanguage: 'text',
		})
		.use(rehypeNamedCode)
		.use(rehypeSlug, { prefix: options.prefix ?? '' })
		.use(rehypeStringify)
		.process(markdown);
	return String(html);
}
