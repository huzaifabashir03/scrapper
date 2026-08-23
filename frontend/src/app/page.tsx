import { JobDashboard } from "@/components/JobDashboard";
import { getJobs } from "@/lib/api";

export const revalidate = 60;

export default async function Home() {
  let initialData;
  try {
    initialData = await getJobs(1, 20);
  } catch {
    initialData = { items: [], total: 0, page: 1, size: 20, pages: 0 };
  }

  return (
    <main className="page-shell">
      <header className="site-header">
        <div className="brand">
          <span className="brand-mark">JR</span>
          <span>Job Radar</span>
        </div>
        <a
          className="telegram-link"
          href="https://t.me/your_channel"
          target="_blank"
          rel="noopener noreferrer"
        >
          Join Telegram <span aria-hidden="true">-&gt;</span>
        </a>
      </header>
      <section className="hero">
        <p className="eyebrow">Live opportunity index</p>
        <h1>
          Find the role
          <br />
          <em>before everyone else.</em>
        </h1>
        <p className="tagline">
          Fresh technical opportunities, collected from across the web and ready
          when you are.
        </p>
      </section>
      <JobDashboard initialData={initialData} />
      <footer className="site-footer">
        <span>JOB RADAR / 2026</span>
        <span>Updated every 60 seconds</span>
      </footer>
    </main>
  );
}
