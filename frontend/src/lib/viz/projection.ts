/** Transformación modelo [m] → pantalla [px], con zoom semántico (el grosor y el texto no se escalan). */
import type { ZoomTransform } from 'd3-zoom';
import type { Bounds } from '$lib/domain/geometry';

export const GROUND_DEPTH = 1.6; // m de terreno visibles bajo la base

export interface Viewport {
	width: number;
	height: number;
	padding: { top: number; right: number; bottom: number; left: number };
}

export interface Projection {
	x(m: number): number;
	y(m: number): number;
	/** píxeles por metro (incluye zoom) */
	k: number;
	width: number;
	height: number;
}

export function makeProjection(b: Bounds, vp: Viewport, zoom: ZoomTransform): Projection {
	const p = vp.padding;
	const W = b.xmax - b.xmin || 1;
	const H = b.ymax - b.ymin + GROUND_DEPTH;
	const k0 = Math.min((vp.width - p.left - p.right) / W, (vp.height - p.top - p.bottom) / H);
	const ox = p.left + (vp.width - p.left - p.right - W * k0) / 2 - b.xmin * k0;
	const oy = p.top + b.ymax * k0;
	return {
		x: (m) => zoom.applyX(ox + m * k0),
		y: (m) => zoom.applyY(oy - m * k0),
		k: k0 * zoom.k,
		width: vp.width,
		height: vp.height
	};
}
