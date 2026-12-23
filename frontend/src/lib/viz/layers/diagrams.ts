import type { MemberOut } from '$lib/api/types';
import type { ElementGeom } from '$lib/domain/geometry';
import { sampleInternal, type ForceKind } from '$lib/domain/mechanics';
import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

const TARGET = 0.07; // fracción del tamaño del edificio que ocupa el valor máximo

export function diagramMax(elements: ElementGeom[], members: Map<number, MemberOut>, kind: ForceKind): number {
	let m = 0;
	for (const e of elements)
		for (const s of sampleInternal(e, members.get(e.id)!.forces, kind, 20)) m = Math.max(m, Math.abs(s.value));
	return m;
}

interface Poly {
	key: string;
	positive: boolean;
	points: string;
}

/**
 * Diagrama de esfuerzos: el momento se dibuja del lado traccionado (convención de ingeniería civil),
 * relleno azul para valores positivos y rojo para negativos.
 */
export function renderDiagram(
	g: Layer,
	elements: ElementGeom[],
	members: Map<number, MemberOut>,
	kind: ForceKind | null,
	p: Projection,
	extent: number,
	userScale: number,
	highlight: number | null
): void {
	const list = kind ? elements : [];
	const vmax = kind ? diagramMax(elements, members, kind) || 1 : 1;
	const f = ((TARGET * extent) / vmax) * userScale;
	const polys: Poly[] = [];
	const outlines: { id: number; d: string }[] = [];
	const labels: { key: string; x: number; y: number; text: string }[] = [];

	for (const e of list) {
		const nx = -e.s;
		const ny = e.c;
		const samples = sampleInternal(e, members.get(e.id)!.forces, kind!);
		const pts = samples.map((s) => {
			const off = (kind === 'moment' ? -s.value : s.value) * f;
			const bx = e.xi + e.c * s.x;
			const by = e.yi + e.s * s.x;
			return { base: [p.x(bx), p.y(by)], tip: [p.x(bx + nx * off), p.y(by + ny * off)], value: s.value };
		});
		for (let k = 0; k < pts.length - 1; k++) {
			const a = pts[k];
			const b = pts[k + 1];
			polys.push({
				key: `${e.id}-${k}`,
				positive: a.value + b.value >= 0,
				points: [a.base, a.tip, b.tip, b.base].map((q) => q.join(',')).join(' ')
			});
		}
		outlines.push({ id: e.id, d: 'M' + pts.map((q) => q.tip.join(',')).join('L') });
		if (elements.length <= 40 || highlight === e.id) {
			for (const q of [pts[0], pts[pts.length - 1]])
				if (Math.abs(q.value) > 0.05 * vmax)
					labels.push({
						key: `${e.id}-${q === pts[0] ? 'i' : 'j'}`,
						x: q.tip[0] + nx * 10,
						y: q.tip[1] - ny * 10,
						text: q.value.toFixed(0)
					});
		}
	}

	g.selectAll<SVGPolygonElement, Poly>('polygon.area')
		.data(polys, (d) => d.key)
		.join('polygon')
		.attr('class', 'area')
		.attr('points', (d) => d.points)
		.style('fill', (d) => (d.positive ? color.positive : color.negative));
	g.selectAll<SVGPathElement, { id: number; d: string }>('path.diagram-outline')
		.data(outlines, (d) => d.id)
		.join('path')
		.attr('class', 'diagram-outline')
		.attr('d', (d) => d.d)
		.style('fill', 'none')
		.style('stroke', (d) => (d.id === highlight ? color.accent : color.muted))
		.attr('stroke-width', (d) => (d.id === highlight ? 2.5 : 1.3));
	g.selectAll<SVGTextElement, (typeof labels)[number]>('text.value')
		.data(labels, (d) => d.key)
		.join('text')
		.attr('class', 'value')
		.attr('x', (d) => d.x)
		.attr('y', (d) => d.y)
		.attr('text-anchor', 'middle')
		.attr('font-size', 9.5)
		.style('fill', color.ink)
		.text((d) => d.text);
}
