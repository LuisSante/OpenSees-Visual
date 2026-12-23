import { describe, expect, it } from 'vitest';
import type { ElementGeom } from './geometry';
import { deflection, internalForce } from './mechanics';

const beam: ElementGeom = {
	id: 1,
	kind: 'beam',
	story: 1,
	i: 1,
	j: 2,
	xi: 0,
	yi: 0,
	xj: 6,
	yj: 0,
	length: 6,
	c: 1,
	s: 0,
	w: -10,
	ei: 1e4,
	b: 0.3,
	h: 0.5,
	overridden: false
};

describe('internalForce', () => {
	it('viga simplemente apoyada: M máx = wL²/8 al centro', () => {
		expect(internalForce([0, 30, 0, 0, 30, 0], -10, 3, 'moment')).toBeCloseTo(45);
	});
	it('cortante cambia de signo al centro y axial es + en tracción', () => {
		expect(internalForce([0, 30, 0], -10, 3, 'shear')).toBeCloseTo(0);
		expect(internalForce([-5, 0, 0], 0, 1, 'axial')).toBe(5);
	});
});

describe('deflection', () => {
	it('con nudos fijos, la flecha al centro es la de viga doblemente empotrada: wL⁴/384EI', () => {
		const [, dy] = deflection(beam, 3, [0, 0, 0], [0, 0, 0], true);
		expect(dy).toBeCloseTo((-10 * 6 ** 4) / (384 * 1e4), 8);
	});
	it('traslación rígida se reproduce exactamente', () => {
		const [dx, dy] = deflection(beam, 2, [0.01, 0.02, 0], [0.01, 0.02, 0], false);
		expect(dx).toBeCloseTo(0.01, 12);
		expect(dy).toBeCloseTo(0.02, 12);
	});
});
