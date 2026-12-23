/** Índices y geometría derivada del modelo devuelto por la API. */
import type { AnalysisResponse, ElementKind, FootingOut, MemberOut, NodeOut } from '$lib/api/types';

export type Vec3 = [number, number, number];

export interface ElementGeom {
	id: number;
	kind: ElementKind;
	story: number;
	i: number;
	j: number;
	xi: number;
	yi: number;
	xj: number;
	yj: number;
	length: number;
	/** cosenos directores del eje local x */
	c: number;
	s: number;
	/** carga uniforme en eje local y [kN/m] */
	w: number;
	ei: number;
	b: number;
	h: number;
	overridden: boolean;
}

export interface Bounds {
	xmin: number;
	xmax: number;
	ymin: number;
	ymax: number;
}

export interface ModelIndex {
	nodes: Map<number, NodeOut>;
	elements: ElementGeom[];
	elementById: Map<number, ElementGeom>;
	members: Map<number, MemberOut>;
	footings: FootingOut[];
	bounds: Bounds;
	/** dimensión característica del edificio [m] (para escalar deformadas y diagramas) */
	extent: number;
}

export function buildIndex(r: AnalysisResponse): ModelIndex {
	const nodes = new Map(r.model.nodes.map((n) => [n.id, n]));
	const elements = r.model.elements.map((e): ElementGeom => {
		const a = nodes.get(e.node_i)!;
		const b = nodes.get(e.node_j)!;
		return {
			id: e.id,
			kind: e.kind,
			story: e.story,
			i: e.node_i,
			j: e.node_j,
			xi: a.x,
			yi: a.y,
			xj: b.x,
			yj: b.y,
			length: e.length,
			c: (b.x - a.x) / e.length,
			s: (b.y - a.y) / e.length,
			w: e.distributed_load,
			ei: e.flexural_rigidity,
			b: e.section.b,
			h: e.section.h,
			overridden: e.overridden
		};
	});
	const xs = r.model.nodes.map((n) => n.x);
	const ys = r.model.nodes.map((n) => n.y);
	const bounds = { xmin: Math.min(...xs), xmax: Math.max(...xs), ymin: Math.min(...ys), ymax: Math.max(...ys) };
	return {
		nodes,
		elements,
		elementById: new Map(elements.map((e) => [e.id, e])),
		members: new Map(r.static.members.map((m) => [m.id, m])),
		footings: r.static.footings,
		bounds,
		extent: Math.max(bounds.xmax - bounds.xmin, bounds.ymax - bounds.ymin, 1)
	};
}

/** Distancia de un punto al segmento AB (en las unidades de entrada). */
export function distanceToSegment(px: number, py: number, ax: number, ay: number, bx: number, by: number): number {
	const dx = bx - ax;
	const dy = by - ay;
	const len2 = dx * dx + dy * dy;
	const t = len2 ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2)) : 0;
	return Math.hypot(px - ax - t * dx, py - ay - t * dy);
}

/** Elementos del mismo grupo de edición. */
export function elementsInScope(all: ElementGeom[], target: ElementGeom, scope: 'one' | 'story' | 'kind'): number[] {
	if (scope === 'one') return [target.id];
	return all
		.filter((e) => e.kind === target.kind && (scope === 'kind' || e.story === target.story))
		.map((e) => e.id);
}
