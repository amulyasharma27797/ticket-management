import { describe, expect, it } from "vitest";

import { ApiError } from "../api/client";
import {
  appendUserTurn,
  ASSISTANT_DISPLAY_NAME,
  buildChaserGreetingMessage,
  CHASER_GREETING_ID,
  getAssistantErrorReply,
  initialAssistantMessages,
  isGreetingOnlyThread,
  normalizeChatMessages,
} from "../utils/assistantMessages";

describe("assistantMessages", () => {
  it("builds a personalized Chaser greeting", () => {
    const greeting = buildChaserGreetingMessage("Admin User");
    expect(greeting.role).toBe("assistant");
    expect(greeting.content).toContain("Hey Admin");
    expect(greeting.content).toContain(ASSISTANT_DISPLAY_NAME);
  });

  it("detects greeting-only thread for starter prompts", () => {
    const greeting = buildChaserGreetingMessage("A");
    expect(isGreetingOnlyThread([greeting])).toBe(true);
    expect(
      isGreetingOnlyThread([
        greeting,
        { id: "u1", role: "user", content: "hi" },
      ]),
    ).toBe(false);
    expect(isGreetingOnlyThread([{ id: CHASER_GREETING_ID, role: "assistant", content: "x" }])).toBe(
      true,
    );
  });

  it("seeds greeting when storage is empty", () => {
    const messages = initialAssistantMessages([], "Sam Lee");
    expect(messages).toHaveLength(1);
    expect(messages[0]?.content).toContain("Hey Sam");
  });

  it("maps SERVICE_UNAVAILABLE to a friendly assistant line", () => {
    const reply = getAssistantErrorReply(
      new ApiError("Assistant LLM is not configured.", "SERVICE_UNAVAILABLE"),
    );
    expect(reply).toContain("still trying");
    expect(reply.toLowerCase()).not.toContain("api");
  });

  it("inserts assistant bridge before consecutive user messages", () => {
    const result = appendUserTurn(
      [{ id: "1", role: "user", content: "first" }],
      { id: "2", role: "user", content: "second" },
    );
    expect(result).toHaveLength(3);
    expect(result[1]?.role).toBe("assistant");
    expect(result[2]?.role).toBe("user");
  });

  it("normalizes stored back-to-back user messages", () => {
    const normalized = normalizeChatMessages([
      { id: "a", role: "user", content: "one" },
      { id: "b", role: "user", content: "two" },
    ]);
    expect(normalized.map((m) => m.role)).toEqual(["user", "assistant", "user"]);
  });
});
