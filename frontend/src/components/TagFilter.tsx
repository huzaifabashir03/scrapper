"use client";

const tags = ["React", "Python", "Node", "Remote", "Full-Stack"];

interface TagFilterProps {
  activeTag?: string;
  onChange: (tag?: string) => void;
}

export function TagFilter({ activeTag, onChange }: TagFilterProps) {
  return (
    <div className="tag-row" aria-label="Filter by technology">
      <button
        className={!activeTag ? "tag active" : "tag"}
        onClick={() => onChange()}
      >
        All roles
      </button>
      {tags.map((tag) => (
        <button
          className={activeTag === tag ? "tag active" : "tag"}
          key={tag}
          onClick={() => onChange(activeTag === tag ? undefined : tag)}
        >
          {tag}
        </button>
      ))}
    </div>
  );
}
