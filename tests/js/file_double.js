export function makeUnreadableFile(failure, name = "a.mp4") {
	const file = new File(["video"], name, { type: "video/mp4" });
	file.slice = () => ({
		arrayBuffer: async () => {
			throw failure;
		},
	});
	return file;
}
