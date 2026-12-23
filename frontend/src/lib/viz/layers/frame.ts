import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from '../projection';
import type { Layer } from '../types';

export interface FrameStyle {
	stroke: (e: ElementGeom) => string;
	width: (e: ElementGeom) => number;
}

/** Ejes de vigas y columnas sin deformar. */
export function renderFrame(g: Layer, elements: ElementGeom[], p: Projection, style: FrameStyle | null): void {
	g.selectAll<SVGLineElement, ElementGeom>('line.member')
		.data(style ? elements : [], (e) => e.id)
		.join('line')
		.attr('class', 'member')
		.attr('x1', (e) => p.x(e.xi))
		.attr('y1', (e) => p.y(e.yi))
		.attr('x2', (e) => p.x(e.xj))
		.attr('y2', (e) => p.y(e.yj))
		.style('stroke', (e) => style!.stroke(e))
		.attr('stroke-width', (e) => style!.width(e))
		.attr('stroke-linecap', 'butt');
}
