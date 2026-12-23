import type { FootingOut } from '$lib/api/types';
import type { DisplacementField } from '$lib/domain/displacements';
import type { ModelIndex } from '$lib/domain/geometry';
import type { Projection } from '../projection';
import { color } from '../style';
import type { Layer } from '../types';

const THICKNESS = 0.6; // m dibujados

export interface FootingOptions {
	rigid: boolean;
	width: number;
	field: DisplacementField | null;
	labels: 'none' | 'pressure' | 'full';
}

/** Zapatas a escala; se trasladan y giran con el campo de desplazamientos activo. */
export function renderFootings(g: Layer, idx: ModelIndex, p: Projection, o: FootingOptions): void {
	const data = idx.footings.map((f) => {
		const n = idx.nodes.get(f.node_id)!;
		const u = o.field?.U.get(f.node_id) ?? [0, 0, 0];
		const fac = o.field?.factor ?? 0;
		return { f, cx: p.x(n.x + fac * u[0]), cy: p.y(n.y + fac * u[1]), deg: (-fac * u[2] * 180) / Math.PI };
	});
	const w = o.rigid ? 20 : o.width * p.k;
	const t = o.rigid ? 6 : THICKNESS * p.k;
	const groups = g
		.selectAll<SVGGElement, (typeof data)[number]>('g.footing')
		.data(data, (d) => d.f.node_id)
		.join((enter) => {
			const e = enter.append('g').attr('class', 'footing');
			e.append('rect');
			e.append('text').attr('class', 'q');
			e.append('text').attr('class', 's');
			return e;
		})
		.attr('transform', (d) => `translate(${d.cx},${d.cy}) rotate(${d.deg})`);
	const bad = (f: FootingOut) => !o.rigid && !f.ok;
	groups
		.select('rect')
		.attr('x', -w / 2)
		.attr('y', 0)
		.attr('width', w)
		.attr('height', t)
		.style('fill', (d) => (o.rigid ? color.struct : bad(d.f) ? color.failFill : color.footing))
		.style('stroke', (d) => (o.rigid ? 'none' : bad(d.f) ? color.fail : color.muted))
		.attr('stroke-width', 1.5);
	const show = !o.rigid && o.labels !== 'none';
	groups
		.select('text.q')
		.attr('y', t + 14)
		.attr('text-anchor', 'middle')
		.attr('font-size', 10)
		.style('fill', (d) => (bad(d.f) ? color.fail : color.ink))
		.text((d) => (show ? `${d.f.max_pressure.toFixed(0)} kPa` : ''));
	groups
		.select('text.s')
		.attr('y', t + 28)
		.attr('text-anchor', 'middle')
		.attr('font-size', 10)
		.style('fill', color.muted)
		.text((d) => (show && o.labels === 'full' ? `↓ ${d.f.settlement_mm.toFixed(2)} mm` : ''));
}
