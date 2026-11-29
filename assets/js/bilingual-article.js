(function () {
  'use strict';

  var article = document.getElementById('article');
  var switcher = document.querySelector('[data-language-switcher]');
  if (!article || !switcher) return;

  var sections = {};
  article.querySelectorAll('[data-article-language]').forEach(function (section) {
    var language = section.getAttribute('data-article-language');
    if (language === 'zh' || language === 'en') sections[language] = section;
  });
  if (!sections.zh || !sections.en) return;

  var buttons = switcher.querySelectorAll('button[data-language]');
  var status = document.querySelector('[data-language-status]');
  var description = document.querySelector('meta[name="description"]');
  var titleSuffix = article.getAttribute('data-post-title-suffix') || ' | Jie Huang';
  var currentLanguage = null;
  var storageKey = 'blog-language';

  function validLanguage(value) {
    return value === 'zh' || value === 'en';
  }

  function requestedLanguage() {
    var params = new URL(window.location.href).searchParams;
    if (params.has('lang')) {
      var requested = params.get('lang');
      return validLanguage(requested) ? requested : 'zh';
    }
    try {
      var saved = localStorage.getItem(storageKey);
      if (validLanguage(saved)) return saved;
    } catch (error) {}
    return 'zh';
  }

  function pairedHash(hash, language) {
    var match = /^#(?:zh|en)-(section-\d+)$/.exec(hash);
    if (!match) return hash;
    var candidate = language + '-' + match[1];
    return document.getElementById(candidate) ? '#' + candidate : hash;
  }

  function showLanguage(language, announce) {
    if (!validLanguage(language)) language = 'zh';
    var changed = language !== currentLanguage;
    var selected = sections[language];
    Object.keys(sections).forEach(function (key) {
      sections[key].hidden = key !== language;
    });
    document.documentElement.lang = language === 'zh' ? 'zh-CN' : 'en';
    article.setAttribute('data-current-language', language);
    buttons.forEach(function (button) {
      button.setAttribute('aria-pressed', String(button.getAttribute('data-language') === language));
    });

    var title = selected.getAttribute('data-title');
    if (title) document.title = title + titleSuffix;
    if (description) description.content = selected.getAttribute('data-description') || '';
    document.querySelectorAll('[data-article-back]').forEach(function (link) {
      link.textContent = language === 'zh' ? '← 返回 Blog' : '← All posts';
    });
    switcher.setAttribute('aria-label', language === 'zh' ? '文章语言' : 'Article language');

    var url = new URL(window.location.href);
    url.searchParams.set('lang', language);
    url.hash = pairedHash(url.hash, language);
    // replaceState keeps the current reading position and does not add a history entry.
    try {
      window.history.replaceState(window.history.state, '', url.href);
    } catch (error) {}
    try {
      localStorage.setItem(storageKey, language);
    } catch (error) {}

    if (status && announce && changed) {
      status.lang = language === 'zh' ? 'zh-CN' : 'en';
      status.textContent = language === 'zh' ? '已切换为中文。' : 'Switched to English.';
    }
    currentLanguage = language;
  }

  buttons.forEach(function (button) {
    button.addEventListener('click', function () {
      var language = button.getAttribute('data-language');
      if (validLanguage(language)) showLanguage(language, true);
    });
  });
  window.addEventListener('popstate', function () {
    showLanguage(requestedLanguage(), true);
  });

  showLanguage(requestedLanguage(), false);
  switcher.hidden = false;
})();
