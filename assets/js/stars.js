(function () {
  'use strict';

  var nodes = document.querySelectorAll('[data-stars]');
  if (!nodes.length) return;
  var cacheKey = 'jie-huang-github-stars-v1';
  var cache = {};
  var groups = {};
  var now = Date.now();
  var maxAge = 60 * 60 * 1000;

  try {
    var saved = JSON.parse(localStorage.getItem(cacheKey));
    if (saved && typeof saved === 'object' && !Array.isArray(saved)) cache = saved;
  } catch (error) {}

  nodes.forEach(function (node) {
    var repo = node.getAttribute('data-stars');
    if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(repo)) return;
    if (!groups[repo]) groups[repo] = [];
    groups[repo].push(node);
  });

  function apply(repo, count) {
    var value = count.toLocaleString('en-US');
    groups[repo].forEach(function (node) {
      node.querySelector('.stat-value').textContent = value;
      node.title = repo + ': ' + value + ' GitHub stars';
      node.setAttribute('aria-label', value + ' GitHub stars');
    });
  }

  Object.keys(groups).forEach(function (repo) {
    var entry = cache[repo];
    if (entry && Number.isInteger(entry.count) && entry.count >= 0 &&
        Number.isFinite(entry.fetchedAt) && entry.fetchedAt <= now) {
      apply(repo, entry.count);
      if (now - entry.fetchedAt < maxAge) return;
    }

    var controller = new AbortController();
    var timeout = setTimeout(function () { controller.abort(); }, 8000);
    fetch('https://api.github.com/repos/' + repo, {
      headers: { 'Accept': 'application/vnd.github+json' },
      signal: controller.signal
    })
      .then(function (response) {
        if (!response.ok) throw new Error('GitHub stars unavailable');
        return response.json();
      })
      .then(function (data) {
        if (!Number.isInteger(data.stargazers_count) || data.stargazers_count < 0) return;
        apply(repo, data.stargazers_count);
        cache[repo] = { count: data.stargazers_count, fetchedAt: Date.now() };
        try { localStorage.setItem(cacheKey, JSON.stringify(cache)); } catch (error) {}
      })
      .catch(function () { /* Keep the last known or verified inline count. */ })
      .finally(function () { clearTimeout(timeout); });
  });
})();
