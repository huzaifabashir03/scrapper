"use client";

import { useEffect, useState } from "react";
import { getJobs, type PaginatedJobResponse } from "@/lib/api";
import { JobCard } from "./JobCard";
import { SearchBar } from "./SearchBar";
import { TagFilter } from "./TagFilter";

interface JobDashboardProps {
  initialData: PaginatedJobResponse;
}

export function JobDashboard({ initialData }: JobDashboardProps) {
  const [data, setData] = useState(initialData);
  const [search, setSearch] = useState("");
  const [tag, setTag] = useState<string>();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!search && !tag) return;
    setLoading(true);
    getJobs(1, initialData.size, search, tag)
      .then(setData)
      .catch(() => setData({ ...initialData, items: [], total: 0, pages: 0 }))
      .finally(() => setLoading(false));
  }, [search, tag, initialData]);

  function updatePage(page: number) {
    setLoading(true);
    getJobs(page, data.size, search, tag)
      .then(setData)
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }

  function updateSearch(value: string) {
    setSearch(value);
    if (!value && !tag) setData(initialData);
  }

  return (
    <>
      <section className="toolbar">
        <SearchBar value={search} onChange={updateSearch} />
        <TagFilter
          activeTag={tag}
          onChange={(value) => {
            setTag(value);
            if (!search && !value) setData(initialData);
          }}
        />
      </section>
      <div className="results-heading">
        <p>
          <strong>{data.total}</strong> opportunities tracked
        </p>
        {loading && <span className="loading">Updating...</span>}
      </div>
      {data.items.length ? (
        <div className="job-grid">
          {data.items.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <strong>No roles found.</strong>
          <span>Try a different search or filter.</span>
        </div>
      )}
      {data.pages > 1 && (
        <nav className="pagination" aria-label="Job pages">
          <button
            disabled={data.page <= 1 || loading}
            onClick={() => updatePage(data.page - 1)}
          >
            Previous
          </button>
          <span>
            Page {data.page} of {data.pages}
          </span>
          <button
            disabled={data.page >= data.pages || loading}
            onClick={() => updatePage(data.page + 1)}
          >
            Next
          </button>
        </nav>
      )}
    </>
  );
}
