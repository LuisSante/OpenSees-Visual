/**
 * Mecánica de vigas a lo largo de un elemento a partir de sus fuerzas de extremo.
 * Convención de OpenSees localForce: [Ni, Vi, Mi, Nj, Vj, Mj] (fuerzas que el nudo ejerce sobre el elemento).
 */
import type { ElementGeom, Vec3 } from './geometry';

export type Forces6 = number[];
export type ForceKind = 'moment' | 'shear' | 'axial';

/** Esfuerzo interno en la abscisa local x (momento con signo de ingeniería: + tracciona abajo). */
export function internalForce(f: Forces6, w: number, x: number, kind: ForceKind): number {
	const [ni, vi, mi] = f;
	switch (kind) {
		case 'moment':
			return -mi + vi * x + (w * x * x) / 2;
		case 'shear':
			return vi + w * x;
		case 'axial':
			return -ni; // + tracción
	}
}

export interface Sample {
	x: number;
	value: number;
}

export function sampleInternal(el: ElementGeom, f: Forces6, kind: ForceKind, n = 30): Sample[] {
	return Array.from({ length: n + 1 }, (_, k) => {
		const x = (el.length * k) / n;
		return { x, value: internalForce(f, el.w, x, kind) };
	});
}

/**
 * Desplazamiento global [dx, dy] en la abscisa x: interpolación de Hermite con los desplazamientos
 * de nudo más, opcionalmente, la flecha propia de la carga uniforme (solución exacta del elemento elástico).
 */
export function deflection(el: ElementGeom, x: number, ui: Vec3, uj: Vec3, withLoad: boolean): [number, number] {
	const { c, s, length: L } = el;
	const xi = x / L;
	const uLi = ui[0] * c + ui[1] * s;
	const vLi = -ui[0] * s + ui[1] * c;
	const uLj = uj[0] * c + uj[1] * s;
	const vLj = -uj[0] * s + uj[1] * c;
	const u = uLi * (1 - xi) + uLj * xi;
	const h1 = 1 - 3 * xi ** 2 + 2 * xi ** 3;
	const h2 = x * (1 - xi) ** 2;
	const h3 = 3 * xi ** 2 - 2 * xi ** 3;
	const h4 = x * (xi ** 2 - xi);
	let v = h1 * vLi + h2 * ui[2] + h3 * vLj + h4 * uj[2];
	if (withLoad && el.w && el.ei) v += (el.w * x * x * (L - x) ** 2) / (24 * el.ei);
	return [u * c - v * s, u * s + v * c];
}
