import type { TaskEvent } from "../lib/api";

interface TaskTimelineProps {
  events: TaskEvent[];
}

export function TaskTimeline({ events }: TaskTimelineProps) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Task Timeline</h2>
      </div>
      <div className="timeline">
        {events.map((event) => (
          <article key={event.id} className="timeline-item">
            <header>
              <strong>{event.event_type}</strong>
              <span>{new Date(event.created_at).toLocaleString()}</span>
            </header>
            <p>{event.summary}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

