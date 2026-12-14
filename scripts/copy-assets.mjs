// Copies self-hosted pixel fonts and the pixel icon subset out of node_modules
// so the Django app never depends on a third-party CDN (keeps the CSP strict).
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const fontsOut = join(root, "static", "fonts");
const iconsOut = join(root, "templates", "icons");
mkdirSync(fontsOut, { recursive: true });
mkdirSync(iconsOut, { recursive: true });

const fonts = [
  ["@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2", "press-start-2p.woff2"],
  ["@fontsource/vt323/files/vt323-latin-400-normal.woff2", "vt323.woff2"],
];
for (const [src, dest] of fonts) {
  copyFileSync(join(root, "node_modules", src), join(fontsOut, dest));
}

const icons = [
  "home", "book-open", "calendar-weeks", "bulletlist", "apple", "crown", "user", "logout",
  "login", "menu", "close", "check", "plus", "trash", "pencil", "heart", "trophy", "fire",
  "zap", "lock", "eye", "arrow-left", "arrow-right", "chevron-left", "chevron-right",
  "human-arms-up", "star", "image", "gear", "shield", "card", "coffee", "calendar", "chart",
  "notes", "gamepad", "sword", "clipboard-note", "save", "upload", "mail", "arrow-up", "clock",
  "map-pin",
];
for (const name of icons) {
  const svg = readFileSync(join(root, "node_modules", "pixelarticons", "svg", `${name}.svg`), "utf8")
    .replace(/\s(width|height)="24"/g, "")
    .replace("<svg ", '<svg aria-hidden="true" focusable="false" ')
    .trim();
  writeFileSync(join(iconsOut, `${name}.svg`), svg + "\n");
}
console.log(`Copied ${fonts.length} fonts and ${icons.length} icons.`);
