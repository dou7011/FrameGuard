import { readFileSync } from "node:fs";

const templateUrl = new URL("../../templates/index.html", import.meta.url);
const styleUrl = new URL("../../static/css/style.css", import.meta.url);
const VOID_TAGS = new Set(["br", "input", "link", "meta"]);
const TOKENS = /<(\/?)([a-z][a-z0-9]*)([^>]*)>|([^<]+)/g;
const ATTRIBUTES = /([\w-]+)(?:="([^"]*)")?/g;

export class ElementDouble extends EventTarget {
	#text = "";

	constructor(tag, page = null) {
		super();
		this.tag = tag;
		this.page = page;
		this.parent = null;
		this.children = [];
		this.attributes = new Map();
		this.dataset = {};
		this.style = {};
		this.classes = new Set();
		this.classList = {
			add: (name) => this.classes.add(name),
			remove: (name) => this.classes.delete(name),
		};
		this.hidden = false;
		this.disabled = false;
		this.value = "";
	}

	get textContent() {
		return this.children.length > 0
			? this.children
					.map((child) =>
						typeof child === "string" ? child : child.textContent,
					)
					.join("")
			: this.#text;
	}

	set textContent(value) {
		this.children = [];
		this.#text = String(value);
	}

	get isShown() {
		return !this.hidden && (this.parent === null || this.parent.isShown);
	}

	append(...children) {
		for (const child of children) {
			if (child instanceof ElementDouble) {
				child.parent = this;
			}
			this.children.push(child);
		}
	}

	replaceChildren(...children) {
		this.textContent = "";
		this.append(...children);
	}

	remove() {
		this.parent.children = this.parent.children.filter(
			(child) => child !== this,
		);
		this.parent = null;
	}

	setAttribute(name, value) {
		this.attributes.set(name, String(value));
	}

	getAttribute(name) {
		return this.attributes.get(name) ?? null;
	}

	removeAttribute(name) {
		this.attributes.delete(name);
	}

	closest(selector) {
		const tags = selector.split(", ");
		return tags.includes(this.tag)
			? this
			: (this.parent?.closest(selector) ?? null);
	}

	findAll(tag) {
		return this.children
			.filter((child) => child instanceof ElementDouble)
			.flatMap((child) => [
				...(child.tag === tag ? [child] : []),
				...child.findAll(tag),
			]);
	}

	focus() {
		if (this.page) {
			this.page.activeElement = this;
		}
	}

	scrollIntoView() {}

	showModal() {
		this.open = true;
	}

	close() {
		this.open = false;
	}

	click() {
		if (!this.disabled) {
			this.onclick?.();
			this.dispatchEvent(new Event("click"));
		}
	}
}

export class CanvasDouble extends ElementDouble {
	drawings = [];

	getContext() {
		return { drawImage: (...drawing) => this.drawings.push(drawing) };
	}
}

function readAttributes(text) {
	return [...text.matchAll(ATTRIBUTES)].map(([, name, value]) => [
		name,
		value ?? "",
	]);
}

function applyAttribute(element, name, value) {
	element.setAttribute(name, value);
	if (name === "id") {
		element.id = value;
	} else if (name === "hidden" || name === "disabled") {
		element[name] = true;
	} else if (name === "value") {
		element.value = value;
	}
}

export class DocumentDouble extends EventTarget {
	constructor({ createVideo }) {
		super();
		this.activeElement = null;
		this.createVideo = createVideo;
		this.createdVideos = [];
		this.byId = new Map();
		this.documentElement = new ElementDouble("html", this);
		this.#build(readFileSync(templateUrl, "utf8"));
	}

	#build(html) {
		const parents = [this.documentElement];
		for (const [, isClosing, tag, attributes, text] of html
			.replace("<!doctype html>", "")
			.matchAll(TOKENS)) {
			if (text !== undefined) {
				if (text.trim()) {
					parents.at(-1).append(text.trim());
				}
			} else if (isClosing) {
				parents.pop();
			} else {
				const element =
					tag === "video" ? this.createVideo() : new ElementDouble(tag, this);
				for (const [name, value] of readAttributes(attributes)) {
					applyAttribute(element, name, value);
				}
				parents.at(-1).append(element);
				if (element.id) {
					this.byId.set(element.id, element);
				}
				if (tag === "body") {
					this.body = element;
				}
				if (!VOID_TAGS.has(tag)) {
					parents.push(element);
				}
			}
		}
	}

	getElementById(id) {
		return this.byId.get(id) ?? null;
	}

	createElement(tag) {
		if (tag === "video") {
			const video = this.createVideo();
			this.createdVideos.push(video);
			return video;
		}
		return tag === "canvas"
			? new CanvasDouble(tag, this)
			: new ElementDouble(tag, this);
	}
}

export function readStyleVariables() {
	const css = readFileSync(styleUrl, "utf8");
	return new Map(
		[...css.matchAll(/(--[\w-]+):\s*([^;]+);/g)].map(([, name, value]) => [
			name,
			value,
		]),
	);
}

class ContextDouble {
	fills = [];
	clips = [];
	lines = [];
	texts = [];
	#start = null;
	#area = null;

	save() {}

	restore() {}

	beginPath() {
		this.#start = null;
		this.#area = null;
	}

	rect(left, top, width, height) {
		this.#area = { left, top, width, height };
	}

	clip() {
		this.clips.push(this.#area);
	}

	moveTo(x, y) {
		this.#start = { x, y };
	}

	lineTo(x, y) {
		this.lines.push({ from: this.#start, to: { x, y } });
	}

	stroke() {}

	fillRect(left, top, width, height) {
		this.fills.push({ left, top, width, height, color: this.fillStyle });
	}

	measureText(text) {
		return { width: text.length * 8 };
	}

	fillText(text, x) {
		this.texts.push({ text, x });
	}
}

export class ChartDouble {
	static created = [];

	constructor(canvas, config) {
		this.canvas = canvas;
		this.config = config;
		this.isDestroyed = false;
		this.ctx = new ContextDouble();
		this.chartArea = { top: 0, bottom: 100 };
		this.scales = {
			x: {
				right: 1000,
				getPixelForValue: (value) => value * 10,
				getValueForPixel: (pixel) => pixel / 10,
			},
		};
		ChartDouble.created.push(this);
	}

	draw() {
		for (const hook of [
			"beforeDatasetsDraw",
			"afterDatasetsDraw",
			"afterDraw",
		]) {
			for (const plugin of this.config.plugins) {
				plugin[hook]?.(this);
			}
		}
		return this.ctx;
	}

	destroy() {
		this.isDestroyed = true;
	}
}

export function installPage({ createVideo }) {
	const page = new DocumentDouble({ createVideo });
	const variables = readStyleVariables();
	ChartDouble.created = [];
	globalThis.document = page;
	globalThis.window = new EventTarget();
	globalThis.Chart = ChartDouble;
	globalThis.getComputedStyle = () => ({
		getPropertyValue: (name) => variables.get(name) ?? "",
	});
	return page;
}

const { setTimeout: scheduleForReal } = globalThis;

export function settle() {
	return new Promise((resolve) => scheduleForReal(resolve, 0));
}
