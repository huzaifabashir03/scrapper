export interface Job {
  id: number;
  job_hash: string;
  title: string;
  company: string | null;
  link: string;
  description: string | null;
  source: string;
  tags: string[] | null;
  scraped_at: string;
}

export interface PaginatedJobResponse {
  items: Job[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const apiUrl =
  process.env.NEXT_PUBLIC_FASTAPI_URL ??
  process.env.FASTAPI_URL ??
  "http://localhost:8000";

const fallbackData = (page: number, size: number): PaginatedJobResponse => ({
  items: [],
  total: 0,
  page,
  size,
  pages: 0,
});

export async function getJobs(
  page: number,
  size: number,
  search?: string,
  tag?: string,
): Promise<PaginatedJobResponse> {
  const params = new URLSearchParams({
    page: String(page),
    size: String(size),
  });
  if (search) params.set("search", search);
  if (tag) params.set("tag", tag);

  try {
    const response = await fetch(`${apiUrl}/api/v1/jobs?${params.toString()}`, {
      next: { revalidate: 60 },
      signal: AbortSignal.timeout(15_000),
    });
    if (!response.ok) {
      throw new Error(`Jobs API returned ${response.status}`);
    }
    return response.json() as Promise<PaginatedJobResponse>;
  } catch (error) {
    if (process.env.NODE_ENV !== "production") {
      console.warn("Jobs API unavailable:", error);
    }
    return fallbackData(page, size);
  }
}
