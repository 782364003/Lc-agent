import type { TaskItem } from "../lib/api";

interface AgentRolePanelProps {
  tasks: TaskItem[];
}

export function AgentRolePanel({ tasks }: AgentRolePanelProps) {
  const roles = tasks
    .filter((task) => task.role !== "orchestrator")
    .map((task) => ({
      id: task.id,
      role: task.role,
      responsibility: String(task.result?.content ?? task.name),
      status: task.status,
    }));

  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Agent Roles</h2>
      </div>
      <div className="role-grid">
        {roles.map((role) => (
          <article key={role.id} className="role-card">
            <header>
              <span>{role.role}</span>
              <strong>{role.status}</strong>
            </header>
            <p>{role.responsibility}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

