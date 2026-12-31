import { useState } from "react";

import { apiPost } from "../api/client";
import type { InterviewMessage, InterviewReport } from "../api/types";
import { streamSse } from "../lib/sse";

export interface InterviewStreamConfig {
  basePath: string;
  finishMode?: "stream" | "json";
}

export function useInterviewStream(
  sessionId: number | null,
  { basePath, finishMode = "stream" }: InterviewStreamConfig,
) {
  const [messages, setMessages] = useState<InterviewMessage[]>([]);
  const [report, setReport] = useState("");
  const [verdict, setVerdict] = useState<string | null>(null);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const appendDelta = (text: string) => {
    setMessages((previous) => {
      const next = [...previous];
      const last = next[next.length - 1];
      if (last && last.role === "assistant") {
        next[next.length - 1] = {
          ...last,
          content: last.content + text,
        };
      } else {
        next.push({
          id: Date.now(),
          role: "assistant",
          content: text,
          created_at: new Date().toISOString(),
        });
      }
      return next;
    });
  };

  const send = async (message: string, code: string) => {
    if (sessionId === null) {
      return;
    }
    setError(null);
    setStreaming(true);
    setMessages((previous) => [
      ...previous,
      {
        id: Date.now(),
        role: "user",
        content: message,
        created_at: new Date().toISOString(),
      },
      {
        id: Date.now() + 1,
        role: "assistant",
        content: "",
        created_at: new Date().toISOString(),
      },
    ]);
    try {
      await streamSse(
        `${basePath}/sessions/${sessionId}/chat`,
        { message, code },
        (event) => {
          if (event.type === "delta" && event.text) {
            appendDelta(event.text);
          } else if (event.type === "error") {
            setError(event.message ?? "Interview error");
          }
        },
      );
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Interview failed.");
    } finally {
      setStreaming(false);
    }
  };

  const finish = async (code: string) => {
    if (sessionId === null) {
      return;
    }
    setError(null);
    setStreaming(true);
    setReport("");
    try {
      const finishUrl = `${basePath}/sessions/${sessionId}/finish`;
      if (finishMode === "json") {
        const result = await apiPost<InterviewReport>(finishUrl, { code });
        setReport(result.report);
        setVerdict(result.verdict);
      } else {
        await streamSse(finishUrl, { code }, (event) => {
          if (event.type === "delta" && event.text) {
            setReport((previous) => previous + event.text);
          } else if (event.type === "error") {
            setError(event.message ?? "Interview error");
          }
        });
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Interview failed.");
    } finally {
      setStreaming(false);
    }
  };

  return {
    messages,
    setMessages,
    report,
    setReport,
    verdict,
    setVerdict,
    send,
    finish,
    streaming,
    error,
  };
}
