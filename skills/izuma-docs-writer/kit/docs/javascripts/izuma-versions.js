/* Izuma documentation kit: the release history of the site.
 *
 * The site holds one version of the documentation per release. Each version
 * sits in its own directory below the site root, beside versions.json, which
 * lists them. On every page this script:
 *
 *   - opens the same page when the reader selects another release, and the
 *     home page of that version when the page does not exist there;
 *   - shows a notice on a page of any version other than the latest.
 *
 * Every address is computed from the page's own address, so the site serves
 * from the root of a host and from any path prefix.
 */
(function () {
  "use strict";

  var config = document.getElementById("__config");
  if (!config) return;
  var base;
  try {
    base = JSON.parse(config.textContent).base;
  } catch (error) {
    return;
  }

  function directory(url) {
    if (url.pathname.slice(-1) !== "/") url.pathname += "/";
    return url;
  }

  // The home of the version in view, the page's path below it, and the site root.
  var home = directory(new URL(base, location.href));
  var page = location.pathname.slice(home.pathname.length);
  var site = new URL("../", home);
  var current = decodeURIComponent(home.pathname.split("/").slice(-2)[0]);

  function open(address) {
    var target = directory(new URL(address, location.href));
    var same = new URL(page, target);
    if (!page) {
      location.assign(target.href);
      return;
    }
    fetch(same.href, { method: "HEAD" }).then(
      function (response) {
        location.assign(response.ok ? same.href + location.hash : target.href);
      },
      function () {
        location.assign(target.href);
      }
    );
  }

  // Runs before the theme's own handler, which opens the home page of the
  // selected version.
  document.addEventListener(
    "click",
    function (event) {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      var link = event.target instanceof Element &&
        event.target.closest("a.md-version__link, a[data-izuma-version]");
      if (!link) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      open(link.href);
    },
    true
  );

  function notice(title) {
    var header = document.querySelector(".md-header");
    if (!header || document.querySelector(".izuma-version-notice")) return;
    var banner = document.createElement("aside");
    banner.className = "md-banner md-banner--warning izuma-version-notice";
    banner.setAttribute("data-md-color-scheme", "default");
    var inner = document.createElement("div");
    inner.className = "md-banner__inner md-grid md-typeset";
    inner.appendChild(document.createTextNode(
      "This page documents release " + title + ". A newer release exists. "
    ));
    var link = document.createElement("a");
    link.href = new URL("latest/", site).href;
    link.setAttribute("data-izuma-version", "latest");
    link.textContent = "Open the latest documentation";
    inner.appendChild(link);
    inner.appendChild(document.createTextNode("."));
    banner.appendChild(inner);
    header.parentNode.insertBefore(banner, header);
  }

  fetch(new URL("versions.json", site).href)
    .then(function (response) {
      return response.ok ? response.json() : null;
    })
    .then(function (versions) {
      if (!Array.isArray(versions)) return;
      for (var i = 0; i < versions.length; i++) {
        var aliases = versions[i].aliases || [];
        if (versions[i].version !== current && aliases.indexOf(current) === -1) continue;
        if (aliases.indexOf("latest") === -1) notice(versions[i].title || versions[i].version);
        return;
      }
    })
    .catch(function () {});
})();
