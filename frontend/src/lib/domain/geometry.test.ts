import { describe, expect, it } from 'vitest';
import { distanceToSegment, elementsInScope, type ElementGeom } from './geometry';

const el = (id: number, kind: 'beam' | 'column', story: number) => ({ id, kind, story }) as ElementGeom;

describe('distanceToSegment', () => {
	it('perpendicular y en los extremos', () => {
		expect(distanceToSegment(1, 1, 0, 0, 2, 0)).toBe(1);
		expect(distanceToSegment(3, 0, 0, 0, 2, 0)).toBe(1);
	});
});

describe('elementsInScope', () => {
	const all = [el(1, 'column', 1), el(2, 'column', 1), el(3, 'column', 2), el(4, 'beam', 1)];
	it('piso y tipo', () => {
		expect(elementsInScope(all, all[0], 'one')).toEqual([1]);
		expect(elementsInScope(all, all[0], 'story')).toEqual([1, 2]);
		expect(elementsInScope(all, all[0], 'kind')).toEqual([1, 2, 3]);
	});
});
