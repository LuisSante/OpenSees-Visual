/** Resultado del último análisis y estado de la petición. */
import { runAnalysis, getCatalog } from '$lib/api/analyses';
import { ApiError } from '$lib/api/client';
import type { AnalysisRequest, AnalysisResponse, Catalog } from '$lib/api/types';
import { buildIndex } from '$lib/domain/geometry';

class AnalysisStore {
	result = $state.raw<AnalysisResponse | null>(null);
	catalog = $state.raw<Catalog | null>(null);
	loading = $state(false);
	error = $state<string | null>(null);
	index = $derived(this.result ? buildIndex(this.result) : null);
	#controller: AbortController | null = null;

	async loadCatalog() {
		try {
			this.catalog = await getCatalog();
		} catch (e) {
			this.error = e instanceof ApiError ? e.message : String(e);
		}
	}

	async run(req: AnalysisRequest) {
		this.#controller?.abort(); // la última petición gana
		const controller = (this.#controller = new AbortController());
		this.loading = true;
		this.error = null;
		try {
			this.result = await runAnalysis(req, controller.signal);
		} catch (e) {
			if (controller.signal.aborted) return;
			this.error = e instanceof ApiError ? e.message : String(e);
		} finally {
			if (this.#controller === controller) this.loading = false;
		}
	}
}

export const analysis = new AnalysisStore();
