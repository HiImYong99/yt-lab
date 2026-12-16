// The main page's two things to try: the free kick (the game's own event, at
// its base odds) and the Growth Card pick. Words and numbers come from
// #home-data, written by _build/build.py.
(function () {
  var node = document.getElementById('home-data');
  if (!node) return;
  var data = JSON.parse(node.textContent);

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function signed(n) { return (n > 0 ? '+' : '−') + Math.abs(n); }

  // Free kick
  var kick = document.getElementById('kick');
  var ask = kick.querySelector('.ask');
  var scenes = {};
  document.querySelectorAll('.kick .scene').forEach(function (img) { scenes[img.dataset.scene] = img; });
  function show(name) {
    Object.keys(scenes).forEach(function (k) { scenes[k].classList.toggle('on', k === name); });
  }

  function play(choice) {
    var roll = Math.random() * 10;
    var out = choice.outcomes[choice.outcomes.length - 1];
    for (var i = 0; i < choice.outcomes.length; i++) {
      roll -= choice.outcomes[i].w;
      if (roll < 0) { out = choice.outcomes[i]; break; }
    }
    show(out.scene);
    var res = el('div', 'res');
    res.appendChild(el('p', 'my', data.kick.my + ': ' + choice.label));
    var title = el('h3', '', out.title);
    title.tabIndex = -1;
    res.appendChild(title);
    res.appendChild(el('p', 'bl', out.text));
    var fx = el('div', 'fx');
    if (out.goals) fx.appendChild(el('span', '', data.kick.goals + ' ' + out.goals));
    if (out.assists) fx.appendChild(el('span', '', data.kick.assists + ' ' + out.assists));
    var trust = el('span', '', data.kick.trust + ' ');
    trust.appendChild(el('b', out.trust > 0 ? 'up' : 'dn', signed(out.trust)));
    fx.appendChild(trust);
    res.appendChild(fx);
    var acts = el('div', 'acts');
    var again = el('button', 'btn ghost', data.kick.again);
    again.type = 'button';
    again.addEventListener('click', function () {
      show('ready');
      kick.replaceChildren(ask);
      ask.querySelector('.opt').focus({ preventScroll: true });
    });
    var go = el('a', 'btn', data.kick.go);
    var android = document.documentElement.classList.contains('is-android');
    go.href = document.querySelector('#get [data-store="' + (android ? 'android' : 'ios') + '"]').href;
    acts.appendChild(again);
    acts.appendChild(go);
    kick.replaceChildren(res, acts);
    title.focus({ preventScroll: true });
  }
  ask.querySelectorAll('.opt').forEach(function (b) {
    b.addEventListener('click', function () { play(data.kick.choices[+b.dataset.c]); });
  });

  // Growth Cards
  var buttons = [].slice.call(document.querySelectorAll('#hand .gc'));
  var deal = document.getElementById('deal');
  var msg = deal.querySelector('.msg');
  var take = deal.querySelector('.btn');
  var first = { msg: msg.textContent, take: take.textContent };
  var picked = null;

  function pick(id) {
    picked = id;
    buttons.forEach(function (b) {
      var on = b.dataset.id === id;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on);
    });
    msg.textContent = id ? data.cards[id].summary : first.msg;
    take.textContent = id ? data.take.replace('{name}', data.cards[id].name) : first.take;
    take.disabled = !id;
    deal.replaceChildren(msg, take);
  }
  function arrow() { var a = el('i', 'arrow', '→'); a.setAttribute('aria-hidden', 'true'); return a; }
  buttons.forEach(function (b) { b.addEventListener('click', function () { pick(b.dataset.id); }); });
  take.addEventListener('click', function () {
    var card = data.cards[picked];
    if (!card) return;
    var gain = el('div', 'gain');
    var big = el('div', 'big');
    big.appendChild(el('small', '', 'OVR'));
    big.appendChild(el('span', '', card.ovr[0]));
    if (card.ovr[1] !== card.ovr[0]) { big.appendChild(arrow()); big.appendChild(el('em', '', card.ovr[1])); }
    gain.appendChild(big);
    if (card.lines.length) {
      var list = el('ul');
      card.lines.forEach(function (l) {
        var li = el('li');
        li.appendChild(el('b', '', l[0]));
        var v = el('span', 'v', l[1] + ' ');
        v.appendChild(arrow());
        v.appendChild(document.createTextNode(' ' + l[2]));
        li.appendChild(v);
        list.appendChild(li);
      });
      gain.appendChild(list);
    }
    if (card.held) gain.appendChild(el('p', '', card.held));
    var retry = el('button', 'btn', data.retry);
    retry.type = 'button';
    retry.addEventListener('click', function () { pick(null); buttons[0].focus({ preventScroll: true }); });
    deal.replaceChildren(gain, retry);
    retry.focus({ preventScroll: true });
  });
})();
