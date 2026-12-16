// Opens the browser trial without leaving the page: in its frame on the web
// page, over everything else from anywhere else and on phones. Without
// JavaScript the same links open /soccer-career/play/ by themselves.
(function () {
  var phone = window.matchMedia('(max-width: 900px)');
  var box = null;

  function frame(link) {
    var f = document.createElement('iframe');
    f.src = link.href;
    f.title = document.title;
    f.allow = 'autoplay; fullscreen; clipboard-write';
    return f;
  }
  function shut() {
    if (!box) return;
    var b = box;
    box = null;
    b.close();
    b.remove();
    document.documentElement.classList.remove('playing-now');
  }
  // The game keeps history of its own while it is open; with its frame gone,
  // one step back drops the entry this page added.
  function leave() {
    shut();
    if (history.state && history.state.play) history.back();
  }
  function open(link) {
    box = document.createElement('dialog');
    box.className = 'playbox';
    var x = document.createElement('button');
    x.type = 'button';
    x.className = 'shut';
    x.setAttribute('aria-label', document.body.dataset.close || 'Close');
    x.addEventListener('click', leave);
    box.appendChild(frame(link));
    box.appendChild(x);
    box.addEventListener('cancel', function (e) { e.preventDefault(); leave(); });
    document.body.appendChild(box);
    document.documentElement.classList.add('playing-now');
    // The phone's back button closes the game, not the page.
    history.pushState({ play: 1 }, '');
    box.showModal();
  }
  window.addEventListener('popstate', shut);

  document.querySelectorAll('[data-play]').forEach(function (link) {
    link.addEventListener('pointerenter', function () {
      if (document.getElementById('warm')) return;
      var hint = document.createElement('link');
      hint.id = 'warm';
      hint.rel = 'prefetch';
      hint.href = new URL('main.dart.js', link.href).href;
      document.head.appendChild(hint);
    }, { once: true });
    link.addEventListener('click', function (e) {
      if (e.button || e.metaKey || e.ctrlKey || e.shiftKey || !window.HTMLDialogElement) return;
      e.preventDefault();
      if (link.dataset.play === 'here' && !phone.matches) link.replaceWith(frame(link));
      else open(link);
    });
  });
})();
