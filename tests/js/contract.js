import { readFileSync } from "node:fs";

const contractUrl = new URL(
	"../../docs/ai/contracts/CT-001.json",
	import.meta.url,
);

export const contract = JSON.parse(readFileSync(contractUrl, "utf8"));

const SERIES_PLACEHOLDER = /^<(\d+) 個(遞增)?數值>$/;

function expand(value) {
	if (Array.isArray(value)) {
		const match = SERIES_PLACEHOLDER.exec(value[0]);
		return match
			? Array.from({ length: Number(match[1]) }, (_, index) => index / 30)
			: value.map(expand);
	}
	if (value !== null && typeof value === "object") {
		return Object.fromEntries(
			Object.entries(value).map(([key, item]) => [key, expand(item)]),
		);
	}
	return value;
}

export function findCase(name) {
	const found = contract.cases.find((item) => item.name === name);
	if (!found) {
		throw new Error(`契約沒有案例：${name}`);
	}
	return expand(found);
}

export function toResponse({ status, headers, body, lines, raw_lines }) {
	if (lines || raw_lines) {
		const texts = raw_lines ?? lines.map((line) => JSON.stringify(line));
		return new Response(texts.map((text) => `${text}\n`).join(""), {
			status,
			headers,
		});
	}
	const content =
		body === null || body === undefined ? null : JSON.stringify(body);
	return new Response(content, { status, headers });
}
