/** Formulario del prototipo 3D. Los valores por defecto coinciden con los del backend. */
import type { Analysis3DRequest, Direction, ExposureKey, LateralKind, SoilKey } from '$lib/api/types';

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
		sections: { column: { b: 0.5, h: 0.5 }, beam: { b: 0.3, h: 0.55 } },
		loads: {
			floor: 5,
			mass_eccentricity: 0,
			lateral: 'seismic' as LateralKind,
			direction: 'y' as Direction,
			wind_speed: 35,
			exposure: 'suburban' as ExposureKey,
			cs: 0.12
		},
		foundation: { soil: 'stiff' as SoilKey, footing_width: 2.5, footing_length: 2.5 },
		modes: 6,
		time_history: {
			enabled: true,
			record: 'tabas_fn',
			scale: 0.3,
			pga: 0.27,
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
