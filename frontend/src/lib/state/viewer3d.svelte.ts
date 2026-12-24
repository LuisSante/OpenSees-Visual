/** Estado del visor 3D: qué se dibuja y cómo. */

export type View3D = 'model' | 'static' | `mode-${number}`;
export type ColorBy = 'utilization' | 'kind';

class Viewer3DStore {
	view = $state<View3D>('static');
	/** multiplicador sobre la amplificación automática de la deformada */
	scale = $state(1);
	colorBy = $state<ColorBy>('utilization');
	slabs = $state(true);
	ghost = $state(true);
	playing = $state(true);
	hoverId = $state<number | null>(null);
	/** posición del puntero sobre el lienzo, para el tooltip */
	pointer = $state<{ x: number; y: number } | null>(null);
	mode = $derived(this.view.startsWith('mode-') ? Number(this.view.slice(5)) : null);
}

export const viewer3d = new Viewer3DStore();
