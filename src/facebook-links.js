function facebookGroupUrl(value) {
  try {
    const url = new URL(value.trim());
    if (url.protocol !== 'https:' || url.port || url.username || url.password ||
        !['facebook.com', 'www.facebook.com', 'm.facebook.com'].includes(url.hostname)) return null;
    if (!/^\/groups\/[A-Za-z0-9._-]+(?:\/(?:posts|permalink)\/[0-9]+)?\/?$/.test(url.pathname)) return null;
    return new URL(url.pathname, 'https://www.facebook.com').href;
  } catch {
    return null;
  }
}

function isFacebookDestination(value) {
  if (facebookGroupUrl(value) === value) return true;
  try {
    const url = new URL(value);
    return url.origin === 'https://www.facebook.com' && !url.username && !url.password && !url.hash &&
      ['/search/groups/', '/search/posts/'].includes(url.pathname) &&
      url.searchParams.size === 1 && Boolean(url.searchParams.get('q')?.trim()) &&
      url.searchParams.get('q').length <= 120;
  } catch {
    return false;
  }
}

if (typeof module !== 'undefined') module.exports = { facebookGroupUrl, isFacebookDestination };
