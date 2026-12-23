import { scaleLinear } from 'd3-scale';
import type { Selection } from 'd3-selection';
import { line } from 'd3-shape';
import { color } from '../style';

export interface Series {
	key: string;
	label: string;
	color: string;
	values: number[];
	decimals: number;
}

const M = { top: 8, right: 16, bottom: 18, left: 56 };
const GAP = 8;

/** Historias en el tiempo apiladas, con cursor en el instante actual y clic para buscar. */
export function renderTimeHistory(
	svg: Selection<SVGSVGElement, unknown, null, undefined>,
	times: number[],
	series: Series[],
	cursor: number,
	size: { width: number; height: number },
	onSeek: (time: number) => void
): void {
	const rowH = (size.height - M.top - M.bottom - GAP * (series.length - 1)) / series.length;
	const x = scaleLinear()
		.domain([0, times.at(-1) ?? 1])
		.range([M.left, size.width - M.right]);
	const rows = svg
		.selectAll<SVGGElement, Series>('g.row')
		.data(series, (s) => s.key)
		.join((enter) => {
			const e = enter.append('g').attr('class', 'row');
			e.append('rect').attr('class', 'bg');
			e.append('line').attr('class', 'zero');
			e.append('path').attr('class', 'trace');
			e.append('circle').attr('class', 'dot');
			e.append('text').attr('class', 'caption');
			return e;
		})
		.attr('transform', (_, i) => `translate(0,${M.top + i * (rowH + GAP)})`);

	rows.each(function (s) {
		const peak = Math.max(...s.values.map(Math.abs)) || 1;
		const y = scaleLinear()
			.domain([-peak, peak])
			.range([rowH - 4, 4]);
		const row = svg.select<SVGGElement>(() => this as SVGGElement);
		row
			.select('rect.bg')
			.attr('x', M.left)
			.attr('width', x.range()[1] - M.left)
			.attr('height', rowH)
			.style('fill', color.surface)
			.style('stroke', color.rule);
		row
			.select('line.zero')
			.attr('x1', M.left)
			.attr('x2', x.range()[1])
			.attr('y1', y(0))
			.attr('y2', y(0))
			.style('stroke', color.rule);
		row
			.select('path.trace')
			.style('fill', 'none')
			.style('stroke', s.color)
			.attr('stroke-width', 1.2)
			.attr(
				'd',
				line<number>()
					.x((_, i) => x(times[i]))
					.y((v) => y(v))(s.values)
			);
		row
			.select('circle.dot')
			.attr('r', 4)
			.style('fill', s.color)
			.attr('cx', x(times[cursor]))
			.attr('cy', y(s.values[cursor]));
		row
			.select('text.caption')
			.attr('x', M.left + 6)
			.attr('y', 13)
			.attr('font-size', 10)
			.style('fill', color.muted)
			.attr('font-weight', 500)
			.style('stroke', color.surface)
			.attr('stroke-width', 4)
			.attr('stroke-linejoin', 'round')
			.attr('paint-order', 'stroke')
			.text(`${s.label}   máx ${peak.toFixed(s.decimals)}   actual ${s.values[cursor].toFixed(s.decimals)}`);
	});

	svg
		.selectAll('line.cursor')
		.data([cursor])
		.join('line')
		.attr('class', 'cursor')
		.attr('x1', x(times[cursor]))
		.attr('x2', x(times[cursor]))
		.attr('y1', M.top)
		.attr('y2', size.height - M.bottom)
		.style('stroke', color.ink);
	svg
		.selectAll<SVGTextElement, number>('text.tick')
		.data(x.ticks(8), (d) => d)
		.join('text')
		.attr('class', 'tick')
		.attr('x', (d) => x(d))
		.attr('y', size.height - 4)
		.attr('text-anchor', 'middle')
		.attr('font-size', 10)
		.style('fill', color.muted)
		.text((d) => `${d} s`);
	svg.style('cursor', 'pointer').on('click', (ev: MouseEvent) => {
		const t = x.invert(ev.offsetX);
		if (t >= 0) onSeek(Math.min(t, times.at(-1) ?? 0));
	});
}
