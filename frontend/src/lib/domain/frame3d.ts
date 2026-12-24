/**
 * Geometría del pórtico espacial para Three.js, sin dependencias de Svelte.
 *
 * El modelo estructural usa Z vertical; Three.js usa Y vertical. Se convierte con
 * (x, y, z) → (x, z, -y), que conserva la orientación (sistema dextrógiro).
 */
import { Matrix4, Vector3 } from 'three';
import type { Analysis3DResponse, Element3DOut, Element3DKind } from '$lib/api/types';

export type Vec3 = [number, number, number];

export const toThree = (x: number, y: number, z: number): Vec3 => [x, z, -y];

/** Dirección (en coordenadas de Three) del peralte h de cada tipo de elemento, antes de deformar. */
const H_DIRECTION: Record<Element3DKind, Vec3> = {
	column: [1, 0, 0], // h en X
	beam_x: [0, 1, 0], // vigas: h vertical
	beam_y: [0, 1, 0]
};

export interface Frame3DIndex {
	/** posición sin deformar de cada nudo, en coordenadas de Three */
	base: Map<number, Vec3>;
	elements: Element3DOut[];
	height: number;
	/** centro del edificio, en coordenadas de Three */
	center: Vec3;
	size: { x: number; y: number; z: number };
}

export function indexFrame(r: Analysis3DResponse): Frame3DIndex {
	const m = r.model;
	const base = new Map(m.nodes.map((n) => [n.id, toThree(n.x, n.y, n.z)] as const));
	const lx = m.bays_x * m.span_x;
	const ly = m.bays_y * m.span_y;
	const height = m.elevations.at(-1) ?? 0;
	return {
		base,
		elements: m.elements,
		height,
		center: toThree(lx / 2, ly / 2, height / 2),
		size: { x: lx, y: ly, z: height }
	};
}

/** Desplazamiento de cada nudo para la vista activa, en coordenadas de Three y sin amplificar. */
export function displacementField(r: Analysis3DResponse, mode: number | null): Map<number, Vec3> {
	const out = new Map<number, Vec3>();
	if (mode === null) {
		for (const [id, u] of Object.entries(r.static.displacements)) out.set(Number(id), toThree(u[0], u[1], u[2]));
	} else {
		const shape = r.modes.find((m) => m.number === mode)?.shape ?? {};
		for (const [id, u] of Object.entries(shape)) out.set(Number(id), toThree(u[0], u[1], u[2]));
	}
	return out;
}

/** Amplificación para que el mayor desplazamiento se vea como una fracción de la altura. */
export function autoAmplification(field: Map<number, Vec3>, height: number, fraction = 0.05): number {
	let peak = 0;
	for (const [x, y, z] of field.values()) peak = Math.max(peak, Math.hypot(x, y, z));
	return peak > 0 ? (fraction * height) / peak : 0;
}

/** Posición deformada de un nudo: base + factor · desplazamiento. */
export function displaced(index: Frame3DIndex, field: Map<number, Vec3>, id: number, factor: number): Vec3 {
	const [x, y, z] = index.base.get(id)!;
	const u = field.get(id);
	return u ? [x + factor * u[0], y + factor * u[1], z + factor * u[2]] : [x, y, z];
}

const _a = new Vector3();
const _b = new Vector3();
const _axis = new Vector3();
const _h = new Vector3();
const _b2 = new Vector3();

/**
 * Matriz de una caja unitaria estirada entre dos nudos: largo en el eje del elemento,
 * h en la dirección del peralte y b en la tercera dirección.
 */
export function memberMatrix(e: Element3DOut, pi: Vec3, pj: Vec3, target = new Matrix4()): Matrix4 {
	_a.set(...pi);
	_b.set(...pj);
	_axis.subVectors(_b, _a);
	const length = _axis.length();
	_axis.divideScalar(length || 1);
	// peralte: la dirección de referencia sin su componente sobre el eje (Gram-Schmidt)
	_h.set(...H_DIRECTION[e.kind]);
	_h.addScaledVector(_axis, -_h.dot(_axis)).normalize();
	_b2.crossVectors(_axis, _h);
	target.makeBasis(_axis.multiplyScalar(length), _h.multiplyScalar(e.h), _b2.multiplyScalar(e.b));
	target.setPosition(_a.add(_b).multiplyScalar(0.5));
	return target;
}

export const KIND_LABEL: Record<Element3DKind, string> = {
	column: 'Columna',
	beam_x: 'Viga en X',
	beam_y: 'Viga en Y'
};

/** Malla de cada losa: los nudos del piso como cuadrícula, dos triángulos por paño. */
export function slabGrid(r: Analysis3DResponse): { levels: number[][]; indices: number[] } {
	const m = r.model;
	const nx = m.bays_x + 1;
	const ny = m.bays_y + 1;
	const byLevel = new Map<number, number[]>();
	for (const n of m.nodes) {
		if (n.level === 0) continue;
		const list = byLevel.get(n.level) ?? [];
		list.push(n.id);
		byLevel.set(n.level, list);
	}
	const indices: number[] = [];
	for (let j = 0; j < ny - 1; j++)
		for (let i = 0; i < nx - 1; i++) {
			const a = j * nx + i;
			const b = a + 1;
			const c = a + nx;
			const d = c + 1;
			indices.push(a, b, d, a, d, c);
		}
	// los nudos llegan ordenados por eje Y y luego por eje X, igual que la cuadrícula
	return { levels: [...byLevel.entries()].sort((p, q) => p[0] - q[0]).map(([, ids]) => ids), indices };
}

export type TimeHistory3D = NonNullable<Analysis3DResponse['time_history']>;

/** Movimiento de cada losa [ux, uy, rz] en el instante t, interpolado entre los cuadros guardados. */
export function floorMotionAt(th: TimeHistory3D, time: number): number[][] {
	const n = th.times.length;
	if (n === 0) return [];
	const dt = n > 1 ? th.times[1] - th.times[0] : 1;
	const s = Math.min(n - 1, Math.max(0, (time - th.times[0]) / dt));
	const k = Math.min(n - 2, Math.floor(s));
	if (k < 0) return th.floors[0];
	const a = s - k;
	return th.floors[k].map((u, i) => u.map((v, c) => v + a * (th.floors[k + 1][i][c] - v)));
}

/**
 * Desplazamiento horizontal de todos los nudos a partir del movimiento de las losas: con diafragma
 * rígido, u = u_cm + rz × (r − r_cm). La base (nivel 0) queda fija en el dibujo.
 */
export function seismicField(r: Analysis3DResponse, th: TimeHistory3D, time: number): Map<number, Vec3> {
	const motion = floorMotionAt(th, time);
	const byLevel = new Map(th.levels.map((level, i) => [level, i]));
	const centers = new Map(r.model.diaphragms.map((d) => [d.level, d]));
	const out = new Map<number, Vec3>();
	for (const n of r.model.nodes) {
		const i = byLevel.get(n.level);
		const d = centers.get(n.level);
		if (i === undefined || !d) continue;
		const [ux, uy, rz] = motion[i];
		out.set(n.id, toThree(ux - rz * (n.y - d.y), uy + rz * (n.x - d.x), 0));
	}
	return out;
}

/** Mayor desplazamiento horizontal de cualquier nudo durante todo el registro (para amplificar). */
export function seismicPeak(r: Analysis3DResponse, th: TimeHistory3D): number {
	const lx = r.model.bays_x * r.model.span_x;
	const ly = r.model.bays_y * r.model.span_y;
	const reach = Math.hypot(lx, ly); // brazo máximo desde el centro de masa (cota superior)
	let peak = 0;
	for (const frame of th.floors)
		for (const [ux, uy, rz] of frame) peak = Math.max(peak, Math.hypot(ux, uy) + Math.abs(rz) * reach);
	return peak;
}
