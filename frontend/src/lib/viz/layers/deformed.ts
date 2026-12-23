import { line } from 'd3-shape';
import type { DisplacementField } from '$lib/domain/displacements';
import type { ElementGeom, Vec3 } from '$lib/domain/geometry';
import { deflection } from '$lib/domain/mechanics';
import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

const SAMPLES = 24;
const ZERO: Vec3 = [0, 0, 0];

/** Forma deformada amplificada de cada elemento. */
export function renderDeformed(
	g: Layer,
	elements: ElementGeom[],
	field: DisplacementField | null,
	p: Projection,
	width: (e: ElementGeom) => number
): void {
	const path = line<[number, number]>();
	g.selectAll<SVGPathElement, ElementGeom>('path.deformed')
		.data(field ? elements : [], (e) => e.id)
		.join('path')
		.attr('class', 'deformed')
		.style('fill', 'none')
		.style('stroke', color.deformed)
		.attr('stroke-linecap', 'round')
		.attr('stroke-width', (e) => Math.max(2, width(e) * 0.5))
		.attr('d', (e) => {
			const ui = field!.U.get(e.i) ?? ZERO;
			const uj = field!.U.get(e.j) ?? ZERO;
			const pts = Array.from({ length: SAMPLES + 1 }, (_, k): [number, number] => {
				const x = (e.length * k) / SAMPLES;
				const [dx, dy] = deflection(e, x, ui, uj, field!.withLoad);
				return [p.x(e.xi + e.c * x + field!.factor * dx), p.y(e.yi + e.s * x + field!.factor * dy)];
			});
			return path(pts);
		});
}
