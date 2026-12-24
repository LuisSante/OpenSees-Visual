/** Resultado del último análisis 3D y estado de la petición (la última petición gana). */
import { runAnalysis3D } from '$lib/api/analyses';
import { ApiError } from '$lib/api/client';
import type { Analysis3DRequest, Analysis3DResponse } from '$lib/api/types';

class Analysis3DStore {
	result = $state.raw<Analysis3DResponse | null>(null);
	loading = $state(false);
	auto = $state(true);
	elapsed = $state<number | null>(null);
	error = $state<string | null>(null);
	#controller: AbortController | null = null;

	async run(req: Analysis3DRequest) {
		this.#controller?.abort();
		const controller = (this.#controller = new AbortController());
		this.loading = true;
		this.error = null;
		const t0 = performance.now();
		try {
			this.result = await runAnalysis3D(req, controller.signal);
			this.elapsed = performance.now() - t0;
		} catch (e) {
			if (controller.signal.aborted) return;
			this.error = e instanceof ApiError ? e.message : String(e);
		} finally {
			if (this.#controller === controller) this.loading = false;
		}
	}
}

export const analysis3d = new Analysis3DStore();
