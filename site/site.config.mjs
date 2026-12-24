// @ts-check
import { resolve } from 'node:path';

export const site = 'https://marlon-sousa.com';
export const base = '/agentic-dev-handbook';
export const repository = 'https://github.com/marlon-sousa/agentic-dev-handbook';

/** The folder of the handbook the pages are made from: this checkout, or a release's. */
export const root = resolve(process.env.HANDBOOK_ROOT || '..');

/** The release the pages show, such as `v0.1.0`, or undefined for work in progress. */
export const version = process.env.HANDBOOK_VERSION || undefined;
