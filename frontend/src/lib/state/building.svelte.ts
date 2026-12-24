/** Estado del formulario del edificio y de las secciones editadas por elemento. */
import type { AnalysisRequest, SectionIn } from '$lib/api/types';

type Required<T> = {
	[K in keyof T]-?: NonNullable<T[K]> extends object ? Required<NonNullable<T[K]>> : NonNullable<T[K]>;
};
export type BuildingForm = Omit<Required<AnalysisRequest>, 'sections'> & {
	sections: { column: SectionIn; beam: SectionIn };
};

export const defaultForm = (): BuildingForm => ({
	geometry: { stories: 4, bays: 3, span: 6, story_height: 3, first_story_height: 3.5 },
	material: { fc: 28 },
	sections: { column: { b: 0.4, h: 0.4 }, beam: { b: 0.3, h: 0.5 } },
	loads: {
		gravity: 25,
		lateral: 'wind',
		wind: { speed: 35, exposure: 'suburban', facade_width: 6 },
		seismic: { cs: 0.15 }
	},
	foundation: { soil: 'medium', footing_width: 2, footing_length: 2 },
	dynamics: {
		modes: 3,
		time_history: { enabled: true, record: 'tabas_fn', scale: 0.3, pga: 0.27, duration: 20, damping: 0.05 }
	}
});

class BuildingStore {
	form = $state(defaultForm());
	overrides = $state<Record<number, SectionIn>>({});
	#mesh = '';

	/**
	 * Getter y no $derived: el $derived quedaba desactualizado tras vaciar `overrides`
	 * (el botón "secciones editadas" no volvía a aparecer). Leer el proxy directamente es igual de reactivo.
	 */
	get overrideCount() {
		return Object.keys(this.overrides).length;
	}

	setSection(ids: number[], section: SectionIn) {
		for (const id of ids) this.overrides[id] = { ...section };
	}

	clearSection(ids: number[]) {
		for (const id of ids) delete this.overrides[id];
	}

	/** Vacía las secciones editadas en el mismo objeto reactivo. */
	clearAll() {
		for (const id of Object.keys(this.overrides)) delete this.overrides[Number(id)];
	}

	/** Serializa el formulario; si cambió la malla (pisos × vanos) los ids ya no aplican y se descartan. */
	toRequest(): AnalysisRequest {
		const mesh = `${this.form.geometry.stories}x${this.form.geometry.bays}`;
		if (this.#mesh && mesh !== this.#mesh && this.overrideCount) this.clearAll();
		this.#mesh = mesh;
		const form = $state.snapshot(this.form);
		return { ...form, sections: { ...form.sections, overrides: $state.snapshot(this.overrides) } };
	}
}

export const building = new BuildingStore();
