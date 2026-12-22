export const Stage = Object.freeze({
	VALIDATING: "validating",
	PREPARING_MODEL: "preparing_model",
	ANALYSIS: "analysis",
	SUMMARIZING: "summarizing",
	CLEANING: "cleaning",
});

export const Status = Object.freeze({
	SUSPECTED: "suspected",
	NONE_DETECTED: "none_detected",
	INSUFFICIENT_EVIDENCE: "insufficient_evidence",
});

export const Device = Object.freeze({
	CPU: "cpu",
	CUDA: "cuda",
});

export const Method = Object.freeze({
	FARNEBACK: "farneback",
	RAFT_SMALL: "raft_small",
});

export const EventKind = Object.freeze({
	DELETION: "deletion",
	FREEZE: "freeze",
	UNDETERMINED: "undetermined",
});

export const Operator = Object.freeze({
	GREATER: ">",
	AT_LEAST: ">=",
	AT_MOST: "<=",
});
