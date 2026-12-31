import { useNavigate, useParams } from "react-router-dom";

import { InterviewSetup } from "../components/InterviewSetup";
import { InterviewWorkspace } from "../components/InterviewWorkspace";
import { useStartInterview } from "../hooks/queries";

export function Interview() {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const start = useStartInterview();
  const id = sessionId ? Number(sessionId) : null;

  if (id !== null) {
    return <InterviewWorkspace sessionId={id} />;
  }

  return (
    <InterviewSetup
      starting={start.isPending}
      onStart={(request) =>
        start.mutate(request, {
          onSuccess: (session) => navigate(`/de/interview/${session.session_id}`),
        })
      }
    />
  );
}
