import type { SoilOut } from '$lib/api/types';
import type { Projection } from '../projection';
import type { Layer } from '../types';

/** Terreno: banda de color del suelo bajo la cota 0, con su nombre. */
export function renderGround(g: Layer, p: Projection, soil: SoilOut, bottom: number): void {
	const y0 = p.y(0);
	const rigid = soil.key === 'rigid';
	const h = Math.max(0, bottom - y0);
	g.selectAll('rect.soil')
		.data([0])
		.join('rect')
		.attr('class', 'soil')
		.attr('x', 0)
		.attr('y', y0)
		.attr('width', p.width)
		.attr('height', h)
		.attr('fill', rigid ? '#e4e7ec' : `${soil.color}66`);
	g.selectAll('rect.texture')
		.data([0])
		.join('rect')
		.attr('class', 'texture')
		.attr('x', 0)
		.attr('y', y0)
		.attr('width', p.width)
		.attr('height', h)
		.attr('fill', 'url(#soil-dots)')
		.attr('opacity', 0.35)
		.style('color', rigid ? '#b0b7c3' : soil.color);
	g.selectAll('line.surface')
		.data([0])
		.join('line')
		.attr('class', 'surface')
		.attr('x1', 0)
		.attr('x2', p.width)
		.attr('y1', y0)
		.attr('y2', y0)
		.attr('stroke', rigid ? '#98a2b3' : soil.color)
		.attr('stroke-width', 2);
	g.selectAll('text.soil-name')
		.data([soil.name])
		.join('text')
		.attr('class', 'soil-name')
		.attr('x', 14)
		.attr('y', bottom - 10)
		.attr('fill', '#667085')
		.attr('font-size', 12)
		.text((d) => d);
}
