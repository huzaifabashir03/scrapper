"use client";

import { useEffect, useState } from "react";

interface SearchBarProps {
  value: string;
  onChange: (value: string) => void;
}

export function SearchBar({ value, onChange }: SearchBarProps) {
  const [draft, setDraft] = useState(value);

  useEffect(() => {
    const timer = window.setTimeout(() => onChange(draft), 350);
    return () => window.clearTimeout(timer);
  }, [draft, onChange]);

  return (
    <label className="search-box">
      <span className="sr-only">Search jobs</span>
      <span className="search-mark">/</span>
      <input
        value={draft}
        onChange={(event) => setDraft(event.target.value)}
        placeholder="Search title, company, or skill"
        type="search"
      />
      <kbd>⌘ K</kbd>
    </label>
  );
}
