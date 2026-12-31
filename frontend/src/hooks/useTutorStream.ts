import { useState } from "react";

import { streamSse } from "../lib/sse";

export interface TutorChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface TutorSendOptions {
  mode?: "chat" | "debrief";
  attemptId?: number;
}

export interface TutorStreamConfig {
  chatUrl: string;
  clearUrl: string;
  buildBody: (
    message: string,
    code: string,
    options: TutorSendOptions,
  ) => unknown;
}

export function useTutorStream({
  chatUrl,
  clearUrl,
  buildBody,
}: TutorStreamConfig) {
  const [messages, setMessages] = useState<TutorChatMessage[]>([]);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const appendDelta = (text: string) => {
    setMessages((previous) => {
      const next = [...previous];
      const last = next[next.length - 1];
      if (last && last.role === "assistant") {
        next[next.length - 1] = {
          role: "assistant",
          content: last.content + text,
        };
      } else {
        next.push({ role: "assistant", content: text });
      }
      return next;
    });
  };

  const send = async (
    message: string,
    code: string,
    options: TutorSendOptions = {},
  ) => {
    setError(null);
    setStreaming(true);
    setMessages((previous) => [
      ...previous,
      { role: "user", content: message },
      { role: "assistant", content: "" },
    ]);
    try {
      await streamSse(chatUrl, buildBody(message, code, options), (event) => {
        if (event.type === "delta" && event.text) {
          appendDelta(event.text);
        } else if (event.type === "error") {
          setError(event.message ?? "Tutor error");
        }
      });
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Tutor failed.");
    } finally {
      setStreaming(false);
    }
  };

  const clear = async () => {
    setError(null);
    try {
      await fetch(clearUrl, { method: "DELETE" });
      setMessages([]);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not clear chat.");
    }
  };

  return { messages, send, clear, streaming, error };
}
