/** Cliente HTTP mínimo con errores normalizados. Toda llamada al backend pasa por aquí. */

export class ApiError extends Error {
	constructor(
		message: string,
		readonly status: number,
		readonly kind?: string
	) {
		super(message);
		this.name = 'ApiError';
	}
}

const BASE = '/api/v1';

interface ValidationIssue {
	loc: (string | number)[];
	msg: string;
}

function describe(detail: unknown): string {
	if (typeof detail === 'string') return detail;
	if (Array.isArray(detail))
		return (detail as ValidationIssue[]).map((d) => `${d.loc.slice(1).join('.')}: ${d.msg}`).join('\n');
	return 'Error desconocido';
}

export async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
	let res: Response;
	try {
		res = await fetch(BASE + path, {
			...init,
			headers: { 'Content-Type': 'application/json', ...init.headers }
		});
	} catch {
		throw new ApiError('No se pudo conectar con el backend (¿está corriendo en :8000?)', 0);
	}
	const body = await res.json().catch(() => null);
	if (!res.ok) throw new ApiError(describe(body?.detail), res.status, body?.type);
	return body as T;
}
