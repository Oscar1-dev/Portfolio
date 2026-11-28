// One source for the site's navigation. The site is a single page: the main
// items scroll to its sections; only the project case studies are separate pages.
//  mainNav   the five header items (desktop bar and mobile menu)
//  moreNav   pages kept out of the header: footer and command palette
//  extraNav  reachable from the command palette only (candidates to retire;
//            see PROJECT_VERIFICATION.md)
// `match` names the page a link stands for (current-page marker); `spy` names
// a home-page section id whose visibility marks the link while it is on screen.
export interface NavLink {
  href: string;
  label: string;
  /** What a visitor finds there (command palette, footer). */
  hint: string;
  match?: 'home' | 'about' | 'projects';
  spy?: string;
  /** Header item with the featured-projects dropdown. */
  dropdown?: boolean;
}

export const mainNav = (base: string): NavLink[] => [
  { href: base, label: 'Home', hint: 'Back to the start', match: 'home' },
  { href: `${base}#about`, label: 'About', hint: 'Who I am, off the clock included', spy: 'about' },
  { href: `${base}#projects`, label: 'Projects', hint: 'The DISC website concept and KUSH', spy: 'projects', match: 'projects', dropdown: true },
  { href: `${base}#experience`, label: 'Currently working on', hint: 'Current roles, study and what I am building', spy: 'experience' },
  { href: `${base}#contact`, label: 'Contact', hint: 'Email, GitHub and TryHackMe', spy: 'contact' },
];

export const moreNav = (base: string): NavLink[] => [
  { href: `${base}#security`, label: 'Cybersecurity', hint: 'Security practice and TryHackMe record', spy: 'security' },
  { href: `${base}learning-log/`, label: 'Journal', hint: 'Development journal: dated project milestones' },
];

export const extraNav = (base: string): NavLink[] => [
  { href: `${base}quotes/`, label: 'Quotes', hint: 'One fresh thought each day' },
  { href: `${base}apis/`, label: 'APIs', hint: 'Search the public API catalogue' },
];
