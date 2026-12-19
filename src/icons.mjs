const paths = {
  right:'<path d="M4 12h16m-7-7 7 7-7 7"/>',
  out:'<path d="M5 19 19 5M6 5h13v13"/>',
  search:'<circle cx="10.7" cy="10.7" r="7.4"/><path d="m16.4 16.3 4.8 4.8"/>',
  book:'<path d="M12 6C8 3.4 5 4 2 4.5v15C6 18 9 18.5 12 20c3-1.5 6-2 10-.5v-15C19 4 16 3.4 12 6v14"/>',
  code:'<path d="m7 6-5 6 5 6m10-12 5 6-5 6M14.5 3l-5 18"/>',
  shell:'<rect x="2" y="4" width="20" height="16" rx="2.8"/><path d="m6 9 3 3-3 3m6 0h5"/>',
  menu:'<path d="M3 5h18M3 12h18M3 19h18"/>',
  close:'<path d="m5 5 14 14M19 5 5 19"/>',
  info:'<circle cx="12" cy="12" r="9.5"/><path d="M12 11v5m0-9v.5"/>',
  github:'<path fill="currentColor" stroke="none" d="M12 .8a11.5 11.5 0 0 0-3.64 22.41c.59.11.8-.25.8-.56v-2.12c-3.27.71-3.96-1.37-3.96-1.37-.53-1.36-1.31-1.72-1.31-1.72-1.07-.72.08-.71.08-.71 1.18.08 1.8 1.21 1.8 1.21 1.05 1.8 2.76 1.28 3.43.98.1-.76.41-1.28.75-1.57-2.61-.3-5.36-1.31-5.36-5.8 0-1.29.46-2.34 1.21-3.16-.12-.3-.52-1.5.12-3.12 0 0 .99-.32 3.25 1.21a11.27 11.27 0 0 1 5.91 0c2.26-1.53 3.25-1.21 3.25-1.21.64 1.62.24 2.82.12 3.12a4.55 4.55 0 0 1 1.21 3.16c0 4.51-2.75 5.5-5.38 5.8.43.37.8 1.08.8 2.18v3.12c0 .31.21.67.81.56A11.5 11.5 0 0 0 12 .8Z"/>'
}
export function icon(name) {
  return `<svg viewBox="0 0 24 24" class="icon" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${paths[name]}</svg>`
}
