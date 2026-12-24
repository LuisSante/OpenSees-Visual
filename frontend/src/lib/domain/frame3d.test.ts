import { describe, expect, it } from 'vitest';
import { Vector3 } from 'three';
import type { Analysis3DResponse, Element3DOut } from '$lib/api/types';
import {
	autoAmplification,
	floorMotionAt,
	memberMatrix,
	seismicField,
	slabGrid,
	toThree,
	type TimeHistory3D,
	type Vec3
} from './frame3d';

const element = (kind: Element3DOut['kind'], b = 0.3, h = 0.6): Element3DOut => ({
	id: 1,
	kind,
	node_i: 1,
	node_j: 2,
	story: 1,
	length: 1,
	b,
	h
});

/** Columnas de la matriz: ejes de la caja ya escalados por largo, h y b. */
function axes(e: Element3DOut, pi: Vec3, pj: Vec3) {
	const x = new Vector3();
	const y = new Vector3();
	const z = new Vector3();
	memberMatrix(e, pi, pj).extractBasis(x, y, z);
	return { x, y, z };
}

describe('toThree', () => {
	it('lleva Z estructural al eje vertical de Three conservando la orientación', () => {
		expect(toThree(1, 2, 3)).toEqual([1, 3, -2]);
	});
});

describe('memberMatrix', () => {
	it('viga en X: largo en X, peralte vertical, ancho en planta', () => {
		const { x, y, z } = axes(element('beam_x'), [0, 3, 0], [6, 3, 0]);
		expect(x.toArray()).toEqual([6, 0, 0]);
		expect(y.y).toBeCloseTo(0.6);
		expect(Math.abs(z.z)).toBeCloseTo(0.3);
	});

	it('columna: largo vertical y peralte en X', () => {
		const { x, y } = axes(element('column'), [0, 0, 0], [0, 3.5, 0]);
		expect(x.y).toBeCloseTo(3.5);
		expect(y.x).toBeCloseTo(0.6);
	});

	it('el peralte sigue perpendicular al eje cuando la barra se inclina', () => {
		const { x, y } = axes(element('column'), [0, 0, 0], [0.4, 3, 0]);
		expect(x.dot(y)).toBeCloseTo(0);
		expect(y.length()).toBeCloseTo(0.6);
	});

	it('se ubica en el punto medio', () => {
		const p = new Vector3().setFromMatrixPosition(memberMatrix(element('beam_y'), [0, 3, 0], [0, 3, -5]));
		expect(p.toArray()).toEqual([0, 3, -2.5]);
	});
});

describe('autoAmplification', () => {
	it('lleva el mayor desplazamiento a una fracción de la altura', () => {
		const field = new Map<number, Vec3>([
			[1, [0.01, 0, 0]],
			[2, [0, 0, -0.02]]
		]);
		expect(autoAmplification(field, 20, 0.05)).toBeCloseTo(50);
		expect(autoAmplification(new Map(), 20)).toBe(0);
	});
});

describe('slabGrid', () => {
	it('dos triángulos por paño y una lista de nudos por piso', () => {
		const nodes = [];
		let id = 1;
		for (let level = 0; level <= 2; level++)
			for (let iy = 0; iy <= 1; iy++)
				for (let ix = 0; ix <= 2; ix++)
					nodes.push({ id: id++, x: ix, y: iy, z: level, level, is_support: level === 0 });
		const r = { model: { nodes, bays_x: 2, bays_y: 1 } } as unknown as Analysis3DResponse;
		const { levels, indices } = slabGrid(r);
		expect(levels).toHaveLength(2);
		expect(levels[0]).toEqual([7, 8, 9, 10, 11, 12]);
		expect(indices).toHaveLength(2 * 2 * 3);
		expect(Math.max(...indices)).toBe(5);
	});
});

describe('sismo 3D', () => {
	const th = {
		levels: [1],
		times: [0, 0.04],
		floors: [[[0, 0, 0]], [[0.01, 0, 0.001]]]
	} as unknown as TimeHistory3D;
	const r = {
		model: {
			nodes: [
				{ id: 1, x: 0, y: 0, z: 0, level: 0, is_support: true },
				{ id: 2, x: 0, y: 0, z: 3, level: 1, is_support: false },
				{ id: 3, x: 4, y: 2, z: 3, level: 1, is_support: false }
			],
			diaphragms: [{ level: 1, x: 2, y: 1, z: 3, mass: 1 }],
			bays_x: 1,
			bays_y: 1,
			span_x: 4,
			span_y: 2
		}
	} as unknown as Analysis3DResponse;

	it('interpola el movimiento de la losa entre cuadros', () => {
		expect(floorMotionAt(th, 0.02)[0]).toEqual([0.005, 0, 0.0005]);
		expect(floorMotionAt(th, 9)[0]).toEqual([0.01, 0, 0.001]);
	});

	it('mueve los nudos como cuerpo rígido: u = u_cm + rz × (r − r_cm)', () => {
		const f = seismicField(r, th, 0.04);
		expect(f.has(1)).toBe(false); // la base no se mueve
		// nudo 3 a (+2, +1) del centro: ux = 0.01 − 0.001·1, uy = 0 + 0.001·2 → Three (x, 0, −y)
		const [x, y, z] = f.get(3)!;
		expect(x).toBeCloseTo(0.009);
		expect(y).toBe(0);
		expect(z).toBeCloseTo(-0.002);
	});
});
