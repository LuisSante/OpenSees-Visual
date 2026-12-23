import type { LateralKind, StoryForceOut } from '$lib/api/types';
import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

interface Arrow {
	level: number;
	x0: number;
	x1: number;
	y: number;
	text: string;
}

/** Flechas de carga lateral por nivel, con longitud proporcional a la fuerza. */
export function renderLoads(
	g: Layer,
	forces: StoryForceOut[],
	kind: LateralKind,
	xLeft: number,
	p: Projection,
	visible: boolean
): void {
	const fmax = Math.max(...forces.map((f) => f.force), 1e-9);
	const tip = p.x(xLeft) - 12;
	const arrows: Arrow[] = visible
		? forces.map((f) => {
				const len = 25 + (60 * f.force) / fmax;
				return { level: f.level, x0: tip - len, x1: tip, y: p.y(f.elevation), text: `${f.force.toFixed(1)} kN` };
			})
		: [];
	const c = kind === 'wind' ? color.wind : color.seismic;
	const gs = g
		.selectAll<SVGGElement, Arrow>('g.arrow')
		.data(arrows, (d) => d.level)
		.join((enter) => {
			const e = enter.append('g').attr('class', 'arrow');
			e.append('line');
			e.append('path');
			e.append('text');
			return e;
		});
	gs.select('line')
		.attr('x1', (d) => d.x0)
		.attr('x2', (d) => d.x1 - 6)
		.attr('y1', (d) => d.y)
		.attr('y2', (d) => d.y)
		.style('stroke', c)
		.attr('stroke-width', 2.5);
	gs.select('path')
		.attr('d', (d) => `M${d.x1},${d.y} l-9,-5 v10 z`)
		.style('fill', c);
	gs.select('text')
		.attr('x', (d) => d.x0 - 4)
		.attr('y', (d) => d.y + 4)
		.attr('text-anchor', 'end')
		.attr('font-size', 10)
		.style('fill', c)
		.text((d) => d.text);
	const top = arrows.at(-1);
	g.selectAll('text.load-title')
		.data(top ? [top] : [])
		.join('text')
		.attr('class', 'load-title')
		.attr('x', (d) => d.x1)
		.attr('y', (d) => d.y - 16)
		.attr('text-anchor', 'end')
		.attr('font-size', 10)
		.style('fill', c)
		.text(kind === 'wind' ? '≋ Viento →' : 'Sismo estático →');
}
