import { request } from './client';
import type { Analysis3DRequest, Analysis3DResponse, AnalysisRequest, AnalysisResponse, Catalog } from './types';

export const runAnalysis = (body: AnalysisRequest, signal?: AbortSignal) =>
	request<AnalysisResponse>('/analyses', { method: 'POST', body: JSON.stringify(body), signal });

export const runAnalysis3D = (body: Analysis3DRequest, signal?: AbortSignal) =>
	request<Analysis3DResponse>('/analyses3d', { method: 'POST', body: JSON.stringify(body), signal });

export const getCatalog = () => request<Catalog>('/catalog');
