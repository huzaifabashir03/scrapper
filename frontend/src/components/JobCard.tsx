import type { Job } from "@/lib/api";

function relativeTime(date: string) {
  const hours = Math.max(
    0,
    Math.floor((Date.now() - new Date(date).getTime()) / 3_600_000),
  );
  if (hours < 1) return "Just now";
  if (hours < 24) return `${hours} hour${hours === 1 ? "" : "s"} ago`;
  const days = Math.floor(hours / 24);
  return `${days} day${days === 1 ? "" : "s"} ago`;
}

export function JobCard({ job }: { job: Job }) {
  return (
    <article className="job-card">
      <div className="card-topline">
        <span className="source-badge">{job.source}</span>
        <time dateTime={job.scraped_at}>{relativeTime(job.scraped_at)}</time>
      </div>
      <h2>{job.title}</h2>
      <p className="company">{job.company || "Company undisclosed"}</p>
      {job.description && <p className="description">{job.description}</p>}
      <div className="card-footer">
        <div className="card-tags">
          {(job.tags || []).map((tag) => (
            <span key={tag}>{tag}</span>
          ))}
        </div>
        <a
          className="apply-link"
          href={job.link}
          target="_blank"
          rel="noopener noreferrer"
        >
          Apply now <span aria-hidden="true">-&gt;</span>
        </a>
      </div>
    </article>
  );
}
