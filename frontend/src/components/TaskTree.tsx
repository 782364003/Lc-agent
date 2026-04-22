import type { TaskItem } from "../lib/api";

interface TaskTreeProps {
  tasks: TaskItem[];
  activeTaskId: string | null;
  onSelect: (taskId: string) => void;
}

function buildDepth(tasks: TaskItem[], parentId: string | null, depth = 0): Array<TaskItem & { depth: number }> {
  const children = tasks.filter((task) => task.parent_id === parentId);
  return children.flatMap((task) => [{ ...task, depth }, ...buildDepth(tasks, task.id, depth + 1)]);
}

export function TaskTree({ tasks, activeTaskId, onSelect }: TaskTreeProps) {
  const root = tasks.find((task) => !task.parent_id) ?? null;
  const ordered = root ? [{ ...root, depth: 0 }, ...buildDepth(tasks, root.id, 1)] : [];

  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Task Tree</h2>
      </div>
      <div className="task-tree">
        {ordered.map((task) => (
          <button
            type="button"
            key={task.id}
            className={`task-node ${activeTaskId === task.id ? "is-active" : ""}`}
            onClick={() => onSelect(task.id)}
            style={{ marginLeft: `${task.depth * 18}px` }}
          >
            <span>{task.name}</span>
            <small>{task.role}</small>
            <strong>{task.status}</strong>
          </button>
        ))}
      </div>
    </section>
  );
}

