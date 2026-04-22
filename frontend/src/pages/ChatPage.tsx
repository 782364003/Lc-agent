import { useEffect, useMemo, useRef, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { AgentRolePanel } from "../components/AgentRolePanel";
import { RetryActionBar } from "../components/RetryActionBar";
import { TaskTimeline } from "../components/TaskTimeline";
import { TaskTree } from "../components/TaskTree";
import { api, type TaskItem } from "../lib/api";
import { useAppStore } from "../store/useAppStore";

function asTaskItem(event: MessageEvent<string>): TaskItem | null {
  const payload = JSON.parse(event.data) as {
    type: string;
    task_id?: string;
    parent_id?: string | null;
    role?: string;
    name?: string;
    status?: string;
    tasks?: TaskItem[];
  };
  if (payload.type === "snapshot") {
    return null;
  }
  if (!payload.task_id || !payload.status || !payload.role || !payload.name) {
    return null;
  }
  return {
    id: payload.task_id,
    parent_id: payload.parent_id ?? null,
    role: payload.role,
    name: payload.name,
    status: payload.status,
  };
}

export function ChatPage() {
  const { session, setSession, tasks, setTasks, activeTaskId, setActiveTaskId, events, setEvents, upsertTask } = useAppStore();
  const [input, setInput] = useState("");
  const [rootTaskId, setRootTaskId] = useState<string | null>(null);
  const initializedRef = useRef(false);

  useEffect(() => {
    if (initializedRef.current) {
      return;
    }
    initializedRef.current = true;
    api.createSession("Primary session").then(setSession);
  }, [setSession]);

  useEffect(() => {
    if (!session) {
      return;
    }
    const source = new EventSource(api.streamUrl(session.id));
    source.onmessage = (event) => {
      const payload = JSON.parse(event.data) as { type: string; tasks?: TaskItem[] };
      if (payload.type === "snapshot" && payload.tasks) {
        setTasks(payload.tasks);
        return;
      }
      const synthetic = asTaskItem(event);
      if (synthetic) {
        upsertTask(synthetic);
      }
    };
    return () => source.close();
  }, [session?.id, setTasks, upsertTask]);

  useEffect(() => {
    if (!rootTaskId) {
      return;
    }
    api.getTaskTree(rootTaskId).then((tree) => setTasks(tree.items));
    api.getTaskEvents(rootTaskId).then(setEvents);
  }, [rootTaskId, setEvents, setTasks]);

  const sendMutation = useMutation({
    mutationFn: async () => {
      if (!session || !input.trim()) {
        return;
      }
      const response = await api.sendMessage(session.id, input);
      setRootTaskId(response.task_id);
      setActiveTaskId(response.task_id);
      const refreshedSession = await api.getSession(session.id);
      setSession(refreshedSession);
      setInput("");
      const tree = await api.getTaskTree(response.task_id);
      setTasks(tree.items);
      const taskEvents = await api.getTaskEvents(response.task_id);
      setEvents(taskEvents);
    },
  });

  const retryMutation = useMutation({
    mutationFn: async () => {
      if (!activeTaskId) {
        return;
      }
      await api.retryTask(activeTaskId);
      if (rootTaskId) {
        const tree = await api.getTaskTree(rootTaskId);
        setTasks(tree.items);
        const taskEvents = await api.getTaskEvents(rootTaskId);
        setEvents(taskEvents);
      }
    },
  });

  const selectedTask = useMemo(() => tasks.find((task) => task.id === activeTaskId) ?? null, [tasks, activeTaskId]);

  useEffect(() => {
    if (!selectedTask || !rootTaskId) {
      return;
    }
    api.getTaskEvents(rootTaskId).then((taskEvents) => {
      setEvents(taskEvents.filter((item) => item.task_id === selectedTask.id || item.task_id === rootTaskId));
    });
  }, [selectedTask?.id, rootTaskId, setEvents, selectedTask]);

  return (
    <main className="shell">
      <section className="hero">
        <div>
          <span className="eyebrow">Lc-agent runtime</span>
          <h1>Chat-first multi-agent workstation</h1>
          <p>Shared context, recoverable tasks, role-aware orchestration, and operator retries in one local-first surface.</p>
        </div>
      </section>
      <section className="layout">
        <section className="chat-column panel">
          <div className="panel-header">
            <h2>Dialogue</h2>
            <span>{session?.id ?? "Creating session..."}</span>
          </div>
          <div className="messages">
            {session?.messages.map((message) => (
              <article key={message.id} className={`message ${message.role}`}>
                <header>{message.role}</header>
                <p>{message.content}</p>
              </article>
            ))}
          </div>
          <form
            className="composer"
            onSubmit={(event) => {
              event.preventDefault();
              sendMutation.mutate();
            }}
          >
            <textarea value={input} onChange={(event) => setInput(event.target.value)} placeholder="Describe the task for the agent system..." />
            <button type="submit" disabled={!session || sendMutation.isPending}>
              Dispatch
            </button>
          </form>
        </section>
        <section className="side-column">
          <TaskTree tasks={tasks} activeTaskId={activeTaskId} onSelect={setActiveTaskId} />
          <AgentRolePanel tasks={tasks} />
          <TaskTimeline events={events} />
          <RetryActionBar
            taskId={activeTaskId}
            disabled={!activeTaskId || retryMutation.isPending}
            onRetry={() => retryMutation.mutate()}
          />
        </section>
      </section>
    </main>
  );
}
