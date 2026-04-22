interface RetryActionBarProps {
  taskId: string | null;
  disabled: boolean;
  onRetry: () => void;
}

export function RetryActionBar({ taskId, disabled, onRetry }: RetryActionBarProps) {
  return (
    <section className="panel action-bar">
      <div>
        <h2>Manual Intervention</h2>
        <p>{taskId ? `Selected task: ${taskId}` : "Select a task to retry."}</p>
      </div>
      <button type="button" disabled={disabled} onClick={onRetry}>
        Retry Task
      </button>
    </section>
  );
}

