import type { Person } from "~/site.config";

function initials(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .map((word) => word[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export function Avatar({ person }: { person: Person }) {
  if (person.avatar) {
    return (
      <img
        className="avatar"
        src={person.avatar}
        alt={person.name}
        width={36}
        height={36}
        loading="lazy"
      />
    );
  }
  return (
    <span className="avatar avatar-initials" aria-hidden="true">
      {initials(person.name)}
    </span>
  );
}

export function PersonItem({ person }: { person: Person }) {
  const content = (
    <>
      <Avatar person={person} />
      <span className="person-text">
        <span className="person-name">{person.name}</span>
        {person.role && <span className="person-role">{person.role}</span>}
      </span>
    </>
  );

  return (
    <li>
      {person.url ? (
        <a className="person" href={person.url} target="_blank" rel="noreferrer">
          {content}
        </a>
      ) : (
        <span className="person">{content}</span>
      )}
    </li>
  );
}
