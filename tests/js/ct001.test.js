import assert from "node:assert/strict";
import test from "node:test";

import { analyzeVideo, cancelJob, reserveJob } from "../../static/js/api.js";
import { ClientErrorCode } from "../../static/js/outcomes.js";
import { contract, findCase, toResponse } from "./contract.js";

const JOB_ID = "job-1";
const VIDEO = new Blob(["video"]);

const CLIENT_ONLY_CASES = new Map([
	["缺少終止事件", ClientErrorCode.STREAM_INCOMPLETE],
	["結果含 NaN", ClientErrorCode.INVALID_RESPONSE],
	["必填欄位改名負例", ClientErrorCode.INVALID_RESPONSE],
	["錯誤物件格式負例", ClientErrorCode.INVALID_RESPONSE],
]);

const UNREACHABLE_CASES = new Set(["不存在的 API 路徑", "不允許的方法"]);

function callClient(request) {
	if (request.method === "DELETE") {
		return cancelJob(JOB_ID);
	}
	return request.path === "/api/jobs"
		? reserveJob()
		: analyzeVideo(JOB_ID, VIDEO);
}

function expectedOutcome({ name, response }) {
	if (CLIENT_ONLY_CASES.has(name)) {
		return { type: "error", code: CLIENT_ONLY_CASES.get(name) };
	}
	if (response.lines) {
		return response.lines.at(-1);
	}
	switch (response.status) {
		case 201:
			return { type: "reserved", job: response.body };
		case 202:
			return { type: "cleaning" };
		case 204:
			return { type: "cleaned" };
		default:
			return { type: "error", ...response.body };
	}
}

for (const { name } of contract.cases) {
	if (UNREACHABLE_CASES.has(name)) {
		continue;
	}
	test(`CT-001 ${name}`, async (context) => {
		const contractCase = findCase(name);
		const fetchMock = context.mock.method(globalThis, "fetch", async () =>
			toResponse(contractCase.response),
		);

		const outcome = await callClient(contractCase.request);

		const [url, options] = fetchMock.mock.calls[0].arguments;
		const path = contractCase.request.path.replace(/\{\w+\}/, JOB_ID);
		assert.equal(url, path);
		assert.equal(options.method, contractCase.request.method);
		if (path.endsWith("/analyze")) {
			assert.equal(options.headers["Content-Type"], "application/octet-stream");
			assert.equal(options.body, VIDEO);
		}
		const expected = expectedOutcome(contractCase);
		if (CLIENT_ONLY_CASES.has(name)) {
			assert.ok(outcome.message.length > 0);
			expected.message = outcome.message;
			expected.cause = outcome.cause;
		}
		assert.deepEqual(outcome, expected);
	});
}

test("前端自產代碼與契約一致", () => {
	assert.deepEqual(
		Object.values(ClientErrorCode).sort(),
		contract.client_error_codes.map(({ code }) => code).sort(),
	);
});
