import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join } from 'node:path';
import { DIST, fileFor } from './dist.mjs';

const TYPES = {
	'.html': 'text/html; charset=utf-8',
	'.css': 'text/css; charset=utf-8',
	'.svg': 'image/svg+xml',
};

/** Serves the built site, as GitHub Pages does, until it is closed. */
export async function serve() {
	const server = createServer(async (request, response) => {
		const file = fileFor((request.url ?? '/').split('?')[0]);
		try {
			if (!file) throw new Error('outside the base');
			const body = await readFile(file);
			response.writeHead(200, { 'Content-Type': TYPES[extname(file)] ?? 'application/octet-stream' });
			response.end(body);
		} catch {
			response.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
			response.end(await readFile(join(DIST, '404.html')).catch(() => 'not found'));
		}
	});
	await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
	const address = server.address();
	const origin = `http://127.0.0.1:${typeof address === 'object' && address ? address.port : 0}`;
	return { origin, close: () => new Promise((resolve) => server.close(resolve)) };
}
