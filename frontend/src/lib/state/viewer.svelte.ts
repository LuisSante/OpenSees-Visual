/** Estado de la visualización: vista activa, escala, zoom, reproducción y selección. */
import { zoomIdentity, type ZoomTransform } from 'd3-zoom';

export type ViewKey =
	'model' | 'deformed' | 'moment' | 'shear' | 'axial' | 'utilization' | 'seismic' | `mode-${number}`;

export interface Editing {
	id: number;
	x: number;
	y: number;
}

class ViewerStore {
	view = $state<ViewKey>('model');
	scale = $state(1);
	zoom = $state.raw<ZoomTransform>(zoomIdentity);
	playing = $state(true);
	speed = $state(1);
	time = $state(0);
	hoverId = $state<number | null>(null);
	editing = $state<Editing | null>(null);
	animated = $derived(this.view === 'seismic' || this.view.startsWith('mode-'));

	select(view: ViewKey) {
		this.view = view;
		this.time = 0;
		this.editing = null;
	}

	/** Reloj de animación con requestAnimationFrame. Devuelve la función para detenerlo. */
	startClock(duration: () => number | null): () => void {
		let last: number | null = null;
		let id = 0;
		const tick = (ts: number) => {
			if (last !== null && this.playing && this.animated) {
				let t = this.time + ((ts - last) / 1000) * this.speed;
				const d = duration();
				if (d !== null && t > d) t = 0;
				this.time = t;
			}
			last = ts;
			id = requestAnimationFrame(tick);
		};
		id = requestAnimationFrame(tick);
		return () => cancelAnimationFrame(id);
	}
}

export const viewer = new ViewerStore();
