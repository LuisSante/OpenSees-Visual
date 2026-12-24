/** Formulario del prototipo 3D. Los valores por defecto coinciden con los del backend. */
import type { Analysis3DRequest, Direction, LateralKind, SoilKey, SystemKey, UseKey, ZoneKey } from '$lib/api/types';

export function default3DForm() {
	return {
		geometry: {
			stories: 5,
			bays_x: 3,
			bays_y: 2,
			span_x: 6,
			span_y: 5,
			story_height: 3,
			first_story_height: 3.5
		},
		material: { fc: 28 },
		sections: { column: { b: 0.55, h: 0.55 }, beam: { b: 0.3, h: 0.6 } },
		loads: {
			use: 'vivienda' as UseKey,
			dead: 4,
			live: 2,
			mass_eccentricity: 0,
			lateral: 'seismic' as LateralKind,
			direction: 'y' as Direction,
			wind_speed: 75,
			seismic: { zone: 4 as ZoneKey, system: 'porticos' as SystemKey }
		},
		foundation: { soil: 'stiff' as SoilKey, footing_width: 2.5, footing_length: 2.5 },
		modes: 6,
		time_history: {
			enabled: true,
			record: 'tabas_fn',
			scale: 1,
			duration: 20,
			damping: 0.05,
			direction: 'y' as Direction
		}
	};
}

class Building3DStore {
	form = $state(default3DForm());

	toRequest(): Analysis3DRequest {
		return $state.snapshot(this.form);
	}
}

export const building3d = new Building3DStore();
