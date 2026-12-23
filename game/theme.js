// Loaded in the head, so that a saved theme is applied before the first paint.
try {
  const saved = localStorage.getItem("one-liner-theme");
  if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
} catch {
  // Storage is blocked: follow the system theme.
}
