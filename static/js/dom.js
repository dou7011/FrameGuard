export function byId(id) {
	return document.getElementById(id);
}

export function create(tag, properties = {}, ...children) {
	const element = document.createElement(tag);
	for (const [name, value] of Object.entries(properties)) {
		if (name.startsWith("aria-")) {
			element.setAttribute(name, value);
		} else {
			element[name] = value;
		}
	}
	element.append(...children);
	return element;
}

export function fillFacts(list, facts) {
	list.replaceChildren(
		...facts.flatMap(([name, value]) => [
			create("dt", {}, name),
			create("dd", {}, value),
		]),
	);
}

export function createTable(caption, headings, rows) {
	return create(
		"table",
		{},
		create("caption", {}, caption),
		create(
			"thead",
			{},
			create(
				"tr",
				{},
				...headings.map((heading) => create("th", { scope: "col" }, heading)),
			),
		),
		create("tbody", {}, ...rows),
	);
}
