import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

/** Flecha con la aceleración del suelo en el instante actual. */
export function renderGroundMotion(g: Layer, p: Projection, xCenter: number, accel: number | null, pga: number): void {
	const data = accel === null ? [] : [accel];
	const x = p.x(xCenter);
	const y = p.y(0) + 1.1 * p.k;
	const gs = g
		.selectAll<SVGGElement, number>('g.ground-arrow')
		.data(data)
		.join((enter) => {
			const e = enter.append('g').attr('class', 'ground-arrow');
			e.append('line');
			e.append('path');
			e.append('text');
			return e;
		});
	const len = (a: number) => (a / (pga || 1)) * 90;
	gs.select('line')
		.attr('x1', x)
		.attr('x2', (a) => x + len(a))
		.attr('y1', y)
		.attr('y2', y)
		.style('stroke', color.seismic)
		.attr('stroke-width', 3);
	gs.select('path')
		.attr('d', (a) => (Math.abs(len(a)) > 6 ? `M${x + len(a)},${y} l${-Math.sign(a) * 9},-6 v12 z` : ''))
		.style('fill', color.seismic);
	gs.select('text')
		.attr('x', x)
		.attr('y', y - 9)
		.attr('text-anchor', 'middle')
		.attr('font-size', 10)
		.style('fill', color.seismic)
		.text((a) => `suelo: ${a.toFixed(3)} g`);
}
