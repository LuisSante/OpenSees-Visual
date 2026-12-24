/** Estado del visor 3D: qué se dibuja y cómo. */

export type View3D = 'model' | 'static' | 'seismic' | `mode-${number}`;
export type ColorBy = 'utilization' | 'kind';

class Viewer3DStore {
	view = $state<View3D>('static');
	/** multiplicador sobre la amplificación automática de la deformada */
	scale = $state(1);
	colorBy = $state<ColorBy>('utilization');
	slabs = $state(true);
	ghost = $state(true);
	playing = $state(true);
	/** instante del sismo [s] y velocidad de reproducción */
	time = $state(0);
	speed = $state(1);
	hoverId = $state<number | null>(null);
	/** posición del puntero sobre el lienzo, para el tooltip */
	pointer = $state<{ x: number; y: number } | null>(null);
	mode = $derived(this.view.startsWith('mode-') ? Number(this.view.slice(5)) : null);
	seismic = $derived(this.view === 'seismic');

	select(view: View3D) {
		this.view = view;
		this.time = 0;
	}
}

export const viewer3d = new Viewer3DStore();
