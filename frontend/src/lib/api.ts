export interface ChatMessage {
  id: string;
  role: string;
  content: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface ChatSession {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: ChatMessage[];
}

export interface TaskItem {
  id: string;
  parent_id: string | null;
  role: string;
  name: string;
  status: string;
  result?: Record<string, unknown>;
}

export interface TaskEvent {
  id: string;
  task_id: string;
  event_type: string;
  summary: string;
  payload: Record<string, unknown>;
  created_at: string;
}

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json() as Promise<T>;
}

export const api = {
  createSession(title: string) {
    return request<ChatSession>("/api/chat/sessions", {
      method: "POST",
      body: JSON.stringify({ title }),
    });
  },
  getSession(sessionId: string) {
    return request<ChatSession>(`/api/chat/sessions/${sessionId}`);
  },
  sendMessage(sessionId: string, content: string) {
    return request<{ task_id: string; session_id: string }>(`/api/chat/sessions/${sessionId}/messages`, {
      method: "POST",
      body: JSON.stringify({ content }),
    });
  },
  getTaskTree(taskId: string) {
    return request<{ root_task_id: string; items: TaskItem[] }>(`/api/tasks/${taskId}/tree`);
  },
  getTaskEvents(taskId: string) {
    return request<TaskEvent[]>(`/api/tasks/${taskId}/events`);
  },
  retryTask(taskId: string) {
    return request<{ status: string; task_id: string }>(`/api/tasks/${taskId}/retry`, { method: "POST" });
  },
  streamUrl(sessionId: string) {
    return `${API_BASE}/api/stream/sessions/${sessionId}`;
  },
};

