try {
  const theme = localStorage.getItem('study-engine.theme.v1');
  if (theme === 'light' || theme === 'dark') document.documentElement.dataset.theme = theme;
} catch { /* The system preference also works without browser storage. */ }
