import { request } from './client';
import type { AnalysisRequest, AnalysisResponse, Catalog } from './types';

export const runAnalysis = (body: AnalysisRequest, signal?: AbortSignal) =>
	request<AnalysisResponse>('/analyses', { method: 'POST', body: JSON.stringify(body), signal });

export const getCatalog = () => request<Catalog>('/catalog');
