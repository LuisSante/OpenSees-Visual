import type { MemberOut } from '$lib/api/types';
import { sectionLabel } from '$lib/domain/format';
import type { ElementGeom } from '$lib/domain/geometry';
import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

export type LabelMode = 'none' | 'section' | 'utilization';

/** Rótulos junto a cada elemento: sección b×h [cm] o porcentaje de utilización. */
export function renderLabels(
	g: Layer,
	elements: ElementGeom[],
	members: Map<number, MemberOut>,
	mode: LabelMode,
	p: Projection,
	width: (e: ElementGeom) => number
): void {
	g.selectAll<SVGTextElement, ElementGeom>('text.label')
		.data(mode === 'none' ? [] : elements, (e) => e.id)
		.join('text')
		.attr('class', 'label')
		.attr('font-size', 10)
		.attr('text-anchor', 'middle')
		.style('fill', (e) =>
			mode === 'section' && e.overridden ? color.edited : mode === 'section' ? color.muted : color.ink
		)
		.attr('transform', (e) => {
			const x = p.x((e.xi + e.xj) / 2);
			const y = p.y((e.yi + e.yj) / 2);
			const off = width(e) / 2 + 6;
			return e.kind === 'beam' ? `translate(${x},${y - off})` : `translate(${x - off},${y}) rotate(-90)`;
		})
		.text((e) =>
			mode === 'section' ? sectionLabel(e.b, e.h) : `${((members.get(e.id)?.utilization ?? 0) * 100).toFixed(0)}%`
		);
}
