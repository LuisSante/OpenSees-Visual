import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from '../projection';
import type { Layer } from '../types';

export interface HitHandlers {
	enter(id: number, ev: PointerEvent): void;
	move(ev: PointerEvent): void;
	leave(): void;
	click(id: number, ev: MouseEvent): void;
}

const HIT_WIDTH = 16;

/** Líneas transparentes y anchas sobre cada elemento para hover/clic, en todas las vistas. */
export function renderHitTargets(
	g: Layer,
	elements: ElementGeom[],
	p: Projection,
	width: (e: ElementGeom) => number,
	h: HitHandlers
): void {
	g.selectAll<SVGLineElement, ElementGeom>('line.hit')
		.data(elements, (e) => e.id)
		.join((enter) =>
			enter
				.append('line')
				.attr('class', 'hit')
				.style('stroke', 'transparent')
				.style('cursor', 'pointer')
				.style('pointer-events', 'stroke')
		)
		.attr('x1', (e) => p.x(e.xi))
		.attr('y1', (e) => p.y(e.yi))
		.attr('x2', (e) => p.x(e.xj))
		.attr('y2', (e) => p.y(e.yj))
		.attr('stroke-width', (e) => Math.max(HIT_WIDTH, width(e) + 6))
		.on('pointerenter', (ev: PointerEvent, e) => h.enter(e.id, ev))
		.on('pointermove', (ev: PointerEvent) => h.move(ev))
		.on('pointerleave', () => h.leave())
		.on('click', (ev: MouseEvent, e) => {
			ev.stopPropagation();
			h.click(e.id, ev);
		});
}
