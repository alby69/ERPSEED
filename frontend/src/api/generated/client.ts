import createClient from 'openapi-fetch';
import type { paths } from './openapi';

const baseUrl = import.meta.env?.VITE_API_URL || 'http://localhost:5000';

/** Typed generated API client; application `apiFetch` remains for legacy JS pages. */
export const apiClient = createClient<paths>({ baseUrl });

export type { components, operations, paths } from './openapi';
