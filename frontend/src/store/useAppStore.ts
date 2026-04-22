import { create } from "zustand";
import type { ChatSession, TaskEvent, TaskItem } from "../lib/api";

interface AppState {
  session: ChatSession | null;
  activeTaskId: string | null;
  tasks: TaskItem[];
  events: TaskEvent[];
  setSession: (session: ChatSession) => void;
  setActiveTaskId: (taskId: string | null) => void;
  setTasks: (tasks: TaskItem[]) => void;
  setEvents: (events: TaskEvent[]) => void;
  upsertTask: (task: TaskItem) => void;
}

export const useAppStore = create<AppState>((set) => ({
  session: null,
  activeTaskId: null,
  tasks: [],
  events: [],
  setSession: (session) => set({ session }),
  setActiveTaskId: (taskId) => set({ activeTaskId: taskId }),
  setTasks: (tasks) => set({ tasks }),
  setEvents: (events) => set({ events }),
  upsertTask: (task) =>
    set((state) => {
      const existing = state.tasks.filter((item) => item.id !== task.id);
      return { tasks: [...existing, task] };
    }),
}));
