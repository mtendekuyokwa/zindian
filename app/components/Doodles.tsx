import type { SVGProps } from "react";

// Hand-drawn marks that give the pages some personality. They are plain
// inline SVG: stroke with currentColor, no external assets, no ids.

type DoodleProps = SVGProps<SVGSVGElement>;

function Doodle({ children, ...props }: DoodleProps) {
  return (
    <svg
      viewBox="0 0 64 64"
      fill="none"
      stroke="currentColor"
      strokeWidth={2.2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      {...props}
    >
      {children}
    </svg>
  );
}

export function Spark(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M32 6C34.5 21 43 29.5 58 32 43 34.5 34.5 43 32 58 29.5 43 21 34.5 6 32 21 29.5 29.5 21 32 6Z" />
    </Doodle>
  );
}

export function Star(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M32 7 38.5 24.5 57 25.5 42.5 37 47.5 55 32 44.5 16.5 55 21.5 37 7 25.5 25.5 24.5Z" />
    </Doodle>
  );
}

export function Spiral(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M33 31C26 30 21 36 24 42 27 49 38 49 43 42 48 35 43 24 34 22 23 20 14 30 16 41 18 54 35 59 46 51 54 45 55 33 49 25" />
    </Doodle>
  );
}

export function Arrow(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M12 16C20 34 28 43 47 47" />
      <path d="M38 39 48 47.5 35 51" />
    </Doodle>
  );
}

export function Bulb(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M32 10C23 10 17 17 17 26 17 33 21 36 24 42H40C43 36 47 33 47 26 47 17 41 10 32 10Z" />
      <path d="M26 48H38M28 53H36" />
      <path d="M25 19C27 15 31 14 34 15" />
      <path d="M11 20 6 17M53 20 58 17M10 34 5 35M54 34 59 35" />
    </Doodle>
  );
}

export function Chart(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M12 10V52H54" />
      <path d="M21 52V38M31 52V29M41 52V34M51 52V18" />
      <path d="M39 13C43 9 47 9 52 11" />
      <path d="M46 10 52 11 51 17" />
    </Doodle>
  );
}

export function Trophy(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M22 10H42V20C42 29 38 34 32 34 26 34 22 29 22 20Z" />
      <path d="M22 14H14C14 22 18 26 23 26M42 14H50C50 22 46 26 41 26" />
      <path d="M32 34V44M24 44H40M28 44 26 54H38L36 44" />
    </Doodle>
  );
}

export function Question(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M20 22C20 12 32 10 38 16 45 23 39 30 33 34 30 36 30 39 30 43" />
      <path d="M30 52H31" />
    </Doodle>
  );
}

export function Squiggle(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M4 34C12 24 18 44 26 34 34 24 40 44 48 34 52 29 56 31 60 30" />
    </Doodle>
  );
}

export function Cloud(props: DoodleProps) {
  return (
    <Doodle {...props}>
      <path d="M16 44C8 44 6 34 13 31 11 22 21 17 27 23 31 14 45 14 47 25 55 24 58 36 50 41 48 44 44 44 42 44Z" />
      <path d="M18 50 15 56M28 50 25 56M38 50 35 56" />
    </Doodle>
  );
}
