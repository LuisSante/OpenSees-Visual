import type { Selection } from 'd3-selection';

/** Grupo SVG sobre el que dibuja cada capa. */
export type Layer = Selection<SVGGElement, unknown, null, undefined>;
