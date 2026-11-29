(function () {
  'use strict';

  var preview = document.getElementById('blog-preview');
  var archive = document.getElementById('blog-list');
  var containers = [preview, archive].filter(Boolean);
  if (!containers.length) return;

  function emptyState(container, message) {
    var note = document.createElement('p');
    note.className = 'blog-empty';
    note.textContent = message;
    container.replaceChildren(note);
  }

  function validDate(value) {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}(?:-\d{2})?$/.test(value)) return false;
    var date = new Date((value.length === 7 ? value + '-01' : value) + 'T00:00:00Z');
    return !isNaN(date.getTime()) && date.toISOString().slice(0, value.length) === value;
  }

  function postURL(value) {
    if (typeof value !== 'string' || !/^\/blog\/[a-z0-9]+(?:-[a-z0-9]+)*\/$/.test(value)) return null;
    return value;
  }

  function imageURL(value) {
    if (typeof value !== 'string' || !value.trim()) return null;
    try {
      var url = new URL(value, location.origin);
      if (url.origin === location.origin && url.pathname.startsWith('/images/')) return url.href;
    } catch (error) {}
    return null;
  }

  function makeCard(post) {
    var card = document.createElement('a');
    card.className = 'blog-card';
    card.href = post.url;
    if (post.lang === 'zh-CN') card.lang = 'zh-CN';

    var cover = imageURL(post.image);
    if (cover) {
      var image = document.createElement('img');
      image.className = 'blog-card-cover';
      if (post.imageFit === 'contain') image.classList.add('blog-card-diagram');
      image.src = cover;
      image.alt = typeof post.imageAlt === 'string' ? post.imageAlt : '';
      image.loading = 'lazy';
      image.width = 640;
      image.height = 360;
      image.addEventListener('error', function () { image.remove(); });
      card.appendChild(image);
    }

    var body = document.createElement('div');
    body.className = 'blog-card-body';
    var time = document.createElement('time');
    time.className = 'blog-date';
    time.dateTime = post.date;
    var fullDate = post.date.length === 7 ? post.date + '-01' : post.date;
    time.textContent = new Intl.DateTimeFormat(post.lang === 'zh-CN' ? 'zh-CN' : 'en', {
      year: 'numeric', month: post.lang === 'zh-CN' ? 'long' : 'short',
      day: post.date.length === 7 ? undefined : 'numeric', timeZone: 'UTC'
    }).format(new Date(fullDate + 'T00:00:00Z'));
    body.appendChild(time);

    var title = document.createElement('h3');
    title.className = 'blog-card-title';
    title.textContent = post.title;
    body.appendChild(title);

    if (typeof post.excerpt === 'string' && post.excerpt.trim()) {
      var excerpt = document.createElement('p');
      excerpt.className = 'blog-card-excerpt';
      excerpt.textContent = post.excerpt;
      body.appendChild(excerpt);
    }
    card.appendChild(body);
    return card;
  }

  fetch('/data/blog-posts.json')
    .then(function (response) {
      if (!response.ok) throw new Error('Unable to load posts');
      return response.json();
    })
    .then(function (data) {
      if (!Array.isArray(data)) throw new Error('Invalid post list');
      var posts = data.filter(function (post) {
        return post && typeof post.title === 'string' && post.title.trim() &&
          validDate(post.date) && postURL(post.url);
      }).sort(function (a, b) { return b.date.localeCompare(a.date); });

      containers.forEach(function (container) {
        if (!posts.length) {
          emptyState(container, 'No posts yet. Stay tuned.');
          return;
        }
        var visible = container === preview ? posts.slice(0, 2) : posts;
        var fragment = document.createDocumentFragment();
        visible.forEach(function (post) { fragment.appendChild(makeCard(post)); });
        container.replaceChildren(fragment);
      });
    })
    .catch(function () {
      containers.forEach(function (container) {
        emptyState(container, 'Posts could not be loaded. Please try refreshing the page.');
      });
    });
})();
