/* DataSpark Domains: menu, domain search, Stripe checkout, order confirmation, hosting plans */
(function () {
  var API = 'https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/domains';
  var PAY = 'https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/stripe-pay';
  var EMAIL = { zoho: ['Zoho Mail', 5], google: ['Google Workspace', 12], microsoft: ['Microsoft 365', 12] };
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var money = function (n) { return '$' + Number(n).toFixed(2); };
  var yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();

  var mb = $('.menu-btn'), nav = $('.nav');
  if (mb) mb.addEventListener('click', function () { var o = nav.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });

  // rotating placeholder ideas
  var ideas = ['yourbusiness.com', 'smithplumbingtx.com', 'bloomandstem.co', 'mainstreetbakery.com', 'dallaslawncare.net'];
  var qs = document.querySelectorAll('.search input');
  if (qs.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var i = 0; setInterval(function () { i = (i + 1) % ideas.length; qs.forEach(function (q) { if (!q.value) q.placeholder = ideas[i]; }); }, 2600);
  }

  function call(body) {
    return fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.error) throw new Error(j.error || 'Something went wrong'); return j; }); });
  }

  var res = $('#results');
  document.querySelectorAll('form.search').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = $('input', f).value.trim(); if (!q) return;
      if (!res) { location.href = 'domains.html?q=' + encodeURIComponent(q) + '#search'; return; }
      history.replaceState(null, '', '?q=' + encodeURIComponent(q) + '#search');
      search(q);
    });
  });

  function search(q) {
    res.innerHTML = '<div class="skel"></div><div class="skel"></div><div class="skel"></div>';
    call({ action: 'search', q: q }).then(function (j) {
      if (!j.results.some(function (r) { return !r.error; })) {
        res.innerHTML = '<p class="err">Search is taking a short break. Please try again in a few minutes, or email <a href="mailto:domains@datasparktech.com">domains@datasparktech.com</a> and we\'ll check it for you.</p>'; return;
      }
      res.innerHTML = j.results.map(function (r, i) {
        var right = r.available ? '<span class="p">' + money(r.price) + (r.renew && r.renew !== r.price ? ' first year<small class="rn">renews ' + money(r.renew) + '/yr</small>' : '/yr') + '</span> <button class="btn ' + (inCart(r.domain) ? 'line' : 'go') + ' sm" data-add="' + esc(r.domain) + '" data-price="' + r.price + '" data-renew="' + (r.renew || r.price) + '">' + (inCart(r.domain) ? 'In cart ✓' : 'Add to cart') + '</button>'
          : r.unsupported ? '<a class="btn line sm" href="contact.html?topic=quote&domain=' + encodeURIComponent(r.domain) + '">Ask for a quote</a>'
          : r.premium ? '<a class="btn line sm" href="contact.html?topic=premium&domain=' + encodeURIComponent(r.domain) + '">Request a quote</a>'
          : '<span class="taken">Taken</span>';
        var tag = r.available ? (i === 0 ? 'Available now' : 'Also available') : r.premium ? 'Premium name' : 'Already registered';
        return '<div class="res' + (i === 0 && r.available ? ' first' : '') + '"><div><div class="d">' + esc(r.domain) + '</div><div class="tag">' + tag + '</div></div><div>' + right + '</div></div>';
      }).join('') + '<p class="small muted" style="margin-top:12px">Every domain includes free WHOIS privacy, DNS and email forwarding. Want it taken? Try adding your city or trade, like "' + esc(q.split('.')[0]) + 'tx".</p>';
    }).catch(function (e) { res.innerHTML = '<p class="err">' + esc(e.message) + '</p>'; });
  }
  if (res) {
    var pre = new URLSearchParams(location.search).get('q');
    if (pre) { var inp = $('#search input'); if (inp) inp.value = pre; search(pre); }
    res.addEventListener('click', function (e) {
      var b = e.target.closest('[data-add]'); if (!b) return;
      var d = b.getAttribute('data-add');
      if (inCart(d)) { openCart(); return; }
      cartAdd(d, Number(b.getAttribute('data-price')), Number(b.getAttribute('data-renew')));
      if (b.animate) b.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.08)' }, { transform: 'scale(1)' }], { duration: 260 });
    });
  }

  // contact page prefill
  var topic = new URLSearchParams(location.search);
  var cm = $('#c-msg'); if (cm && topic.get('domain')) cm.value = 'I\'d like a quote for ' + topic.get('domain') + '.';

  var co = $('#co');
  if (co) $('.x', co).addEventListener('click', function () { co.close(); });
  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok && !j.status || j.error && !j.status) throw new Error(j.error || 'Something went wrong'); return j; }); });
  }
  var fmtDate = function (d) { return new Date(d + 'T12:00:00').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }); };

  // back from Stripe after buying a domain: confirm and register
  var qp = new URLSearchParams(location.search);
  if (co && qp.get('paid')) {
    var sid = qp.get('paid'), bodyEl = $('#coBody');
    history.replaceState(null, '', location.pathname);
    bodyEl.innerHTML = '<div class="done"><h2>Registering your domain…</h2><div class="skel" style="margin-top:20px"></div><p class="small muted">Payment received. This takes a few seconds, please keep this window open.</p></div>';
    co.showModal();
    var tries = 0;
    (function confirm() {
      post(API, { action: 'confirm_session', session_id: sid }).then(function (j) {
        if (j.cart) {
          if (j.status === 'processing' && ++tries < 15) { setTimeout(confirm, 2500); return; }
          try { localStorage.removeItem('ds_cart_v1'); } catch (e) { /* */ } memCart = []; paintFab();
          var ok = j.results.filter(function (x) { return x.status === 'registered'; });
          bodyEl.innerHTML = '<div class="done"><h2>' + (ok.length === j.results.length ? 'Your domains are registered.' : ok.length ? 'Most of your domains are registered.' : 'We couldn\'t register those domains') + '</h2>' +
            '<ul class="cart-done">' + j.results.map(function (x) { return '<li><b>' + esc(x.domain) + '</b> <span>' + (x.status === 'registered' ? (x.expires_on ? 'registered until ' + esc(fmtDate(x.expires_on)) : 'registered') : x.status === 'refunded' ? 'not available, refunded' : x.status === 'paid' ? 'still processing' : x.status === 'needs_manual' ? 'payment received, finishing registration (we\'ll email you)' : 'our team will follow up') + '</span></li>'; }).join('') + '</ul>' +
            '<p>Your receipt is on its way. Manage everything in your <a href="https://websites.datasparktech.com/portal/#domains">portal</a> by signing in with your email.</p><p>Next: <a href="hosting.html">host a website</a> or <a href="email.html">add business email</a>.</p></div>';
          return;
        }
        if (j.kind === 'transfer' && (j.status === 'transfer_pending' || j.status === 'needs_manual')) {
          bodyEl.innerHTML = '<div class="done"><h2>Transfer started for ' + esc(j.domain) + '</h2><p>Payment received and your receipt is on its way. ' + (j.status === 'transfer_pending' ? 'Your current registrar may email you to approve the move; approving speeds it up.' : 'Our team is submitting the transfer now and will email you within one business day.') + ' Most transfers finish within 5 to 7 days, and your website and email keep working.</p><button class="btn" onclick="this.closest(\'dialog\').close()">Done</button></div>';
        } else if (j.status === 'registered') {
          bodyEl.innerHTML = '<div class="done"><h2>' + esc(j.domain) + ' is yours.</h2><p>Your receipt is on its way' + (j.expires_on ? ', and it\'s registered until <b>' + esc(fmtDate(j.expires_on)) + '</b>' : '') + '.</p><p>Next: <a href="hosting.html">host a website on it</a> (free plan available) or <a href="websites.html">have us build one for $99</a>.</p><button class="btn" onclick="this.closest(\'dialog\').close()">Done</button></div>';
        } else if ((j.status === 'processing' || j.status === 'unpaid') && ++tries < 15) {
          setTimeout(confirm, 2500);
        } else {
          bodyEl.innerHTML = '<div class="done"><h2>' + (j.status === 'refunded' ? 'We couldn\'t register that domain' : 'Still working on it') + '</h2><p>' + esc(j.error || 'Your payment is safe. We\'ll email you as soon as the registration finishes.') + '</p><p>Questions? Email <a href="mailto:domains@datasparktech.com">domains@datasparktech.com</a>.</p></div>';
        }
      }).catch(function (e) { bodyEl.innerHTML = '<div class="done"><h2>Something went wrong</h2><p class="err">' + esc(e.message) + '</p><p>Your payment is safe. Email <a href="mailto:domains@datasparktech.com">domains@datasparktech.com</a> and we\'ll sort it out.</p></div>'; });
    })();
  } else if (qp.get('cancelled') && qp.get('cart')) {
    var cn = document.createElement('p'); cn.className = 'small muted'; cn.style.textAlign = 'center'; cn.textContent = 'Checkout cancelled. No payment was taken, and your cart is saved.';
    var r1 = $('#results'); if (r1 && r1.parentNode) r1.parentNode.insertBefore(cn, r1);
  } else if (qp.get('cancelled') && qp.get('q')) {
    var note = document.createElement('p'); note.className = 'small muted'; note.style.textAlign = 'center'; note.textContent = 'Checkout cancelled. No payment was taken.';
    var r0 = $('#results'); if (r0 && r0.parentNode) r0.parentNode.insertBefore(note, r0);
  }

  // transfer-in form
  var tf = $('#tform');
  if (tf) {
    if (qp.get('q')) $('#t-domain').value = qp.get('q');
    var showT = function () { var d = $('#t-domain').value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/.*$/, ''); var t = d.slice(d.indexOf('.') + 1); var p = window.DS_PRICES && window.DS_PRICES[t]; $('#t-price').textContent = d.indexOf('.') > 0 ? (p ? 'Transfer price: ' + money(p[1]) + ' (includes one extra year).' : 'We can\'t transfer .' + t + ' yet. Email us and we\'ll help.') : ''; };
    post(API, { action: 'config' }).then(function (j) { window.DS_PRICES = j.prices; showT(); }).catch(function () {});
    $('#t-domain').addEventListener('input', showT);
    tf.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = $('#t-msg'), btn = $('button[type=submit]', tf); msg.textContent = '';
      if (!$('#t-agree').checked) { msg.textContent = 'Please tick the box to agree to the terms.'; return; }
      btn.disabled = true; btn.textContent = 'Opening secure checkout...';
      post(API, { action: 'transfer_order', domain: $('#t-domain').value, auth_code: $('#t-code').value, name: $('#t-name').value, email: $('#t-email').value, phone: $('#t-phone').value, agree: true })
        .then(function (j) { location.href = j.url; })
        .catch(function (err) { msg.textContent = err.message; btn.disabled = false; btn.textContent = 'Continue to payment'; });
    });
  }

  // ---------- cart: several domains, one checkout ----------
  var CART = 'ds_cart_v1';
  function cartGet() { try { var c = JSON.parse(localStorage.getItem(CART) || '[]'); return Array.isArray(c) ? c.slice(0, 10) : []; } catch (e) { return []; } }
  function cartSave(c) { try { localStorage.setItem(CART, JSON.stringify(c)); } catch (e) { /* private mode: cart lives for this page only */ } memCart = c; paintFab(); }
  var memCart = cartGet();
  var itemCost = function (it) { return Math.round((it.price + it.renew * (it.years - 1)) * 100) / 100; };
  var cartTotal = function (c) { return Math.round(c.reduce(function (t, it) { return t + itemCost(it); }, 0) * 100) / 100; };
  var inCart = function (d) { return memCart.some(function (it) { return it.domain === d; }); };
  function cartAdd(domain, price, renew) {
    var c = memCart.slice();
    if (!c.some(function (it) { return it.domain === domain; })) {
      if (c.length >= 10) { alert('Your cart can hold up to 10 domains. Check out first, then add more.'); return; }
      c.push({ domain: domain, price: price, renew: renew || price, years: 1 });
    }
    cartSave(c);
  }
  var fab = null;
  function paintFab() {
    if (!co) return;
    if (!fab) {
      fab = document.createElement('button'); fab.type = 'button'; fab.className = 'cart-fab'; fab.setAttribute('aria-label', 'Open cart');
      fab.addEventListener('click', openCart); document.body.appendChild(fab);
    }
    var n = memCart.length;
    fab.hidden = !n;
    fab.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.6 12.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.5L21 8H6"/></svg><span>Cart · ' + n + ' domain' + (n === 1 ? '' : 's') + ' · ' + money(cartTotal(memCart)) + '</span>';
    document.querySelectorAll('[data-add]').forEach(function (b) {
      var on = inCart(b.getAttribute('data-add'));
      b.textContent = on ? 'In cart ✓' : 'Add to cart'; b.className = 'btn sm ' + (on ? 'line' : 'go');
    });
  }

  function openCart() {
    var body = $('#coBody');
    if (!memCart.length) { body.innerHTML = '<div class="done"><h2 id="coT">Your cart is empty</h2><p>Search for a name and press <b>Add to cart</b>. You can buy up to 10 domains in one checkout.</p></div>'; co.showModal(); return; }
    var list = function () {
      return memCart.map(function (it, i) {
        return '<div class="cart-row"><div><div class="d">' + esc(it.domain) + '</div><div class="small muted">' + money(it.price) + (it.renew !== it.price ? ' first year, then ' + money(it.renew) + '/yr' : '/yr') + '</div></div>' +
          '<select data-yrs="' + i + '" aria-label="Years for ' + esc(it.domain) + '">' + [1, 2, 3, 5].map(function (y) { return '<option value="' + y + '"' + (y === it.years ? ' selected' : '') + '>' + y + ' yr' + (y > 1 ? 's' : '') + '</option>'; }).join('') + '</select>' +
          '<b class="amt">' + money(itemCost(it)) + '</b><button type="button" class="rm" data-rm="' + i + '" aria-label="Remove ' + esc(it.domain) + '">×</button></div>';
      }).join('');
    };
    body.innerHTML =
      '<h2 id="coT">Your cart</h2><div class="muted small">Free WHOIS privacy on every domain · domains are non-refundable once registered</div>' +
      '<div id="cartList" class="cart-list">' + list() + '</div>' +
      '<p class="small" style="margin:8px 0 0"><a href="domains.html#search" id="keepShop">+ Add another domain</a></p>' +
      '<form id="cf" novalidate>' +
      '<div class="f2"><div><label for="f_name">Full name</label><input id="f_name" type="text" autocomplete="name" required></div>' +
      '<div><label for="f_email">Email</label><input id="f_email" type="email" autocomplete="email" required></div></div>' +
      '<div class="f2"><div><label for="f_phone">Phone</label><input id="f_phone" type="tel" autocomplete="tel" required></div>' +
      '<div><label for="f_org">Business name (optional)</label><input id="f_org" type="text" autocomplete="organization"></div></div>' +
      '<label for="f_l1">Street address</label><input id="f_l1" type="text" autocomplete="address-line1" required>' +
      '<div class="f2"><div><label for="f_city">City</label><input id="f_city" type="text" autocomplete="address-level2" required></div>' +
      '<div class="f2" style="gap:8px"><div><label for="f_state">State</label><input id="f_state" type="text" autocomplete="address-level1" required></div><div><label for="f_zip">ZIP</label><input id="f_zip" type="text" autocomplete="postal-code" required></div></div></div>' +
      '<p class="small muted" style="margin:6px 0 0">Registries require the owner\'s details for every domain. Privacy keeps them out of public WHOIS.</p>' +
      '<div class="addon"><label><input type="checkbox" id="f_mail"> Add business email (billed monthly, free setup)</label>' +
      '<div class="row" id="mailrow" hidden><select id="f_mdom" aria-label="Email on which domain"></select><select id="f_prov" aria-label="Email provider">' + Object.keys(EMAIL).map(function (k) { return '<option value="' + k + '">' + EMAIL[k][0] + ' - $' + EMAIL[k][1] + '/user/mo</option>'; }).join('') + '</select>' +
      '<select id="f_users" aria-label="Mailboxes">' + [1, 2, 3, 4, 5, 10].map(function (n) { return '<option>' + n + '</option>'; }).join('') + '</select></div>' +
      '<div class="small muted" id="mailnote" hidden style="margin-top:6px">Not charged today. We\'ll email you to set it up, then bill monthly.</div></div>' +
      '<label class="check"><input type="checkbox" id="f_agree" required> <span>I agree to the <a href="terms.html" target="_blank">domain terms</a>, the <a href="registration-agreement.html" target="_blank">registration agreement</a> and the <a href="refund-policy.html" target="_blank">refund policy</a>, including that domain registrations are non-refundable.</span></label>' +
      '<div class="total"><span>Due today</span><span id="tot"></span></div>' +
      '<p class="small muted" style="margin:4px 0 0;text-align:right">Have a promo code? Add it on the payment page.</p>' +
      '<p class="err" id="cerr" role="alert"></p><div id="pp"></div></form>';
    if (!co.open) co.showModal();
    var refresh = function () {
      if (!memCart.length) { co.close(); return; }
      $('#cartList').innerHTML = list(); $('#tot').textContent = money(cartTotal(memCart));
      $('#f_mdom').innerHTML = memCart.map(function (it) { return '<option>' + esc(it.domain) + '</option>'; }).join('');
    };
    refresh();
    $('#cartList').addEventListener('change', function (e) { var s = e.target.closest('[data-yrs]'); if (!s) return; var c = memCart.slice(); c[+s.getAttribute('data-yrs')] = Object.assign({}, c[+s.getAttribute('data-yrs')], { years: Number(s.value) }); cartSave(c); refresh(); });
    $('#cartList').addEventListener('click', function (e) { var b = e.target.closest('[data-rm]'); if (!b) return; var c = memCart.slice(); c.splice(+b.getAttribute('data-rm'), 1); cartSave(c); refresh(); });
    $('#keepShop').addEventListener('click', function (e) { if ($('#results')) { e.preventDefault(); co.close(); var si = $('#search input'); if (si) si.focus(); } });
    $('#f_mail').onchange = function () { $('#mailrow').hidden = $('#mailnote').hidden = !this.checked; };
    function collect() {
      var v = function (id) { return $('#' + id).value.trim(); };
      var f = { name: v('f_name'), email: v('f_email'), phone: v('f_phone'), address: { org: v('f_org'), line1: v('f_l1'), city: v('f_city'), state: v('f_state'), zip: v('f_zip'), country: 'US' } };
      if (!f.name || !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(f.email) || f.phone.replace(/\D/g, '').length < 10 || !f.address.line1 || !f.address.city || !f.address.state || !f.address.zip) return { err: 'Please fill in your name, email, phone and full address.' };
      if (!$('#f_agree').checked) return { err: 'Please accept the domain terms, registration agreement and refund policy.' };
      f.agree = true;
      f.addons = $('#f_mail').checked ? [{ provider: $('#f_prov').value, users: Number($('#f_users').value), domain: $('#f_mdom').value }] : [];
      return f;
    }
    var cerr = $('#cerr');
    var btn = document.createElement('button'); btn.type = 'submit'; btn.className = 'btn go'; btn.style.width = '100%'; btn.textContent = 'Continue to secure payment';
    $('#pp').appendChild(btn);
    var pm = document.createElement('p'); pm.className = 'small muted'; pm.style.textAlign = 'center'; pm.textContent = 'Card, Apple Pay or Google Pay. Processed securely by Stripe.'; $('#pp').appendChild(pm);
    $('#cf').addEventListener('submit', function (e) {
      e.preventDefault();
      var f = collect(); if (f.err) { cerr.textContent = f.err; return; }
      cerr.textContent = ''; btn.disabled = true; btn.textContent = 'Opening secure checkout…';
      var req = memCart.length === 1
        ? Object.assign({ action: 'create_order', domain: memCart[0].domain, years: memCart[0].years }, f)
        : Object.assign({ action: 'create_cart_order', items: memCart.map(function (it) { return { domain: it.domain, years: it.years }; }) }, f);
      fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(req) })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          if (j.url) { location.href = j.url; return; }
          if (j.unavailable && j.unavailable.length) { cartSave(memCart.filter(function (it) { return j.unavailable.indexOf(it.domain) < 0; })); refresh(); }
          throw new Error(j.error || 'Something went wrong');
        })
        .catch(function (err) { cerr.textContent = err.message; btn.disabled = false; btn.textContent = 'Continue to secure payment'; });
    });
  }
  function openCheckout(domain, price, renew) { cartAdd(domain, price, renew); openCart(); }
  paintFab();
  window.DSCart = { add: cartAdd, has: function (d) { return inCart(d); }, open: openCart };

  // ---------- hosting plans ----------
  var hp = $('#plans');
  if (hp) {
    var state = { type: 'static', interval: 'month' };
    var PRICES = { free: 0 }; // monthly prices printed on the plan cards from the price list
    document.querySelectorAll('[data-tier][data-month]').forEach(function (c) { PRICES[c.dataset.tier] = Number(c.dataset.month); });
    function paint() {
      document.querySelectorAll('[data-type]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.type === state.type); });
      document.querySelectorAll('[data-interval]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.interval === state.interval); });
      document.querySelectorAll('.plan[data-tier]').forEach(function (c) {
        var t = c.dataset.tier, m = PRICES[t], yearly = state.interval === 'year';
        var amt = $('.amt', c), per = $('.per', c), sub = $('.sub', c);
        if (t === 'free') { amt.textContent = '$0'; per.textContent = '/forever'; sub.textContent = state.type === 'wordpress' ? 'Static sites only' : 'No card needed'; }
        else { amt.textContent = '$' + (yearly ? m * 10 : m); per.textContent = yearly ? '/year' : '/month'; sub.textContent = yearly ? '$' + (m * 10 / 12).toFixed(2) + '/mo, 2 months free' : 'or $' + (m * 10) + '/year (2 months free)'; }
        c.classList.toggle('off', t === 'free' && state.type === 'wordpress');
      });
      document.querySelectorAll('[data-show]').forEach(function (el) { el.hidden = el.dataset.show !== state.type; });
    }
    document.querySelectorAll('[data-type]').forEach(function (b) { b.addEventListener('click', function () { state.type = b.dataset.type; paint(); }); });
    document.querySelectorAll('[data-interval]').forEach(function (b) { b.addEventListener('click', function () { state.interval = b.dataset.interval; paint(); }); });
    paint();
    var hd = $('#hd'), hb = $('#hdBody');
    if (hd) $('.x', hd).addEventListener('click', function () { hd.close(); });
    document.querySelectorAll('[data-pick]').forEach(function (b) {
      b.addEventListener('click', function () {
        var tier = b.dataset.pick;
        if (tier === 'free' && state.type === 'wordpress') { state.type = 'static'; paint(); }
        var m = PRICES[tier], yearly = state.interval === 'year', price = tier === 'free' ? 'Free' : '$' + (yearly ? m * 10 : m) + (yearly ? '/year' : '/month');
        var label = (state.type === 'wordpress' ? 'WordPress' : 'Website') + ' hosting: ' + b.closest('.plan').querySelector('h3').textContent;
        hb.innerHTML = '<h2>' + esc(label) + '</h2><div class="muted small">' + price + (tier === 'free' ? ' · no card needed' : ' · cancel any time · 14-day money-back guarantee') + '</div>' +
          '<form id="hf" novalidate><div class="f2"><div><label for="h_name">Full name</label><input id="h_name" autocomplete="name" required></div><div><label for="h_email">Email</label><input id="h_email" type="email" autocomplete="email" required></div></div>' +
          '<div class="f2"><div><label for="h_biz">Business or site name</label><input id="h_biz" autocomplete="organization"></div><div><label for="h_dom">Domain (optional)</label><input id="h_dom" placeholder="yourbusiness.com" autocapitalize="off"></div></div>' +
          (tier === 'free' ? '' : '<label class="check"><input type="checkbox" id="h_move"> <span>Move my existing site for me (free)</span></label><textarea id="h_md" rows="2" hidden placeholder="Where is it hosted now? Any notes?"></textarea>') +
          '<label class="check"><input type="checkbox" id="h_agree" required> <span>I agree to the <a href="terms.html#hosting" target="_blank">hosting terms</a>, <a href="refund-policy.html" target="_blank">refund policy</a> and <a href="terms.html#aup" target="_blank">acceptable use policy</a>.</span></label>' +
          '<p class="err" id="herr" role="alert"></p><button class="btn go" style="width:100%" type="submit">' + (tier === 'free' ? 'Create my free site' : 'Continue to secure payment') + '</button>' +
          (tier === 'free' ? '' : '<p class="small muted" style="text-align:center">Card, Apple Pay or Google Pay. Processed securely by Stripe.</p>') + '</form>';
        hd.showModal();
        var mv = $('#h_move'); if (mv) mv.onchange = function () { $('#h_md').hidden = !mv.checked; };
        $('#hf').addEventListener('submit', function (e) {
          e.preventDefault();
          var v = function (id) { var el = $('#' + id); return el ? el.value.trim() : ''; }, herr = $('#herr'), go = $('#hf button[type=submit]');
          if (!v('h_name') || !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(v('h_email'))) { herr.textContent = 'Please add your name and a valid email.'; return; }
          if (!$('#h_agree').checked) { herr.textContent = 'Please accept the hosting terms.'; return; }
          go.disabled = true; go.textContent = 'One moment…';
          post(PAY, { action: 'hosting_checkout', tier: tier, type: state.type, interval: state.interval, shown_price: tier === 'free' ? 0 : (state.interval === 'year' ? PRICES[tier] * 10 : PRICES[tier]), name: v('h_name'), email: v('h_email'), business: v('h_biz'), domain: v('h_dom'), move: mv ? mv.checked : false, move_details: v('h_md'), agree: true })
            .then(function (j) {
              if (j.url) { location.href = j.url; return; }
              hb.innerHTML = '<div class="done"><h2>Your free site is ready to upload.</h2><p>We emailed you a link. Sign in to your portal with <b>' + esc(v('h_email')) + '</b>, open <b>Hosting</b>, and upload your site as a ZIP. It goes live in seconds.</p><a class="btn go" href="' + esc(j.next) + '#hosting">Open my portal</a></div>';
            }).catch(function (err) { herr.textContent = err.message; go.disabled = false; go.textContent = 'Try again'; });
        });
      });
    });
    // ---------- servers & SSL ----------
    document.querySelectorAll('[data-stab]').forEach(function (b) {
      b.addEventListener('click', function () {
        document.querySelectorAll('[data-stab]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        document.querySelectorAll('[data-spanel]').forEach(function (pn) { pn.hidden = pn.dataset.spanel !== b.dataset.stab; });
      });
    });
    document.querySelectorAll('[data-goto]').forEach(function (a) { a.addEventListener('click', function () { var t = document.querySelector('[data-stab="' + a.dataset.goto + '"]'); if (t) t.click(); }); });
    function paintServers() {
      document.querySelectorAll('.plan.srv').forEach(function (c) {
        if (c.dataset.kind === 'ssl') return;
        var m = Number(c.dataset.month), y = state.interval === 'year';
        $('.amt', c).textContent = '$' + (y ? m * 10 : m); $('.per', c).textContent = y ? '/year' : '/month';
        $('.srv-sub', c).textContent = y ? '$' + (m * 10 / 12).toFixed(2) + '/mo, 2 months free' : 'or $' + (m * 10) + '/year (2 months free)';
      });
    }
    document.querySelectorAll('[data-interval]').forEach(function (b) { b.addEventListener('click', paintServers); });
    paintServers();
    if (document.querySelector('[data-kind="dedicated"]')) post(PAY, { action: 'stock' }).then(function (j) {
      Object.keys(j.in_stock || {}).forEach(function (k) { if (j.in_stock[k]) return; var b = document.querySelector('[data-product="' + k + '"]'); if (b) { b.disabled = true; b.textContent = 'Sold out for now'; b.classList.add('sold'); } });
    }).catch(function () {});
    document.querySelectorAll('[data-product]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (b.classList.contains('sold')) return;
        var kind = b.dataset.kind, ssl = kind === 'ssl', card = b.closest('.plan'), m = Number(card.dataset.month), y = !ssl && state.interval === 'year';
        var price = ssl ? '$' + m + '/year' : '$' + (y ? m * 10 : m) + (y ? '/year' : '/month');
        hb.innerHTML = '<h2>' + esc(b.dataset.label) + '</h2><div class="muted small">' + price + (kind === 'dedicated' || ssl ? ' · set up by our team' : ' · cancel any time · 14-day money-back guarantee') + '</div>' +
          '<form id="pf" novalidate><div class="f2"><div><label for="p_name">Full name</label><input id="p_name" autocomplete="name" required></div><div><label for="p_email">Email</label><input id="p_email" type="email" autocomplete="email" required></div></div>' +
          '<div class="f2"><div><label for="p_biz">Business name</label><input id="p_biz" autocomplete="organization"></div><div><label for="p_dom">' + (ssl ? 'Domain to secure' : 'Domain (optional)') + '</label><input id="p_dom" placeholder="' + (kind === 'ssl' && b.dataset.product === 'ssl_wild' ? '*.yourbusiness.com' : 'yourbusiness.com') + '" autocapitalize="off"' + (ssl ? ' required' : '') + '></div></div>' +
          (ssl ? '' : '<label for="p_notes">Anything we should know? (operating system, apps, current host)</label><textarea id="p_notes" rows="2"></textarea>') +
          '<label class="check"><input type="checkbox" id="p_agree" required> <span>I agree to the <a href="terms.html#hosting" target="_blank">terms</a>, <a href="refund-policy.html" target="_blank">refund policy</a> and <a href="terms.html#aup" target="_blank">acceptable use policy</a>.</span></label>' +
          '<p class="err" id="perr" role="alert"></p><button class="btn go" style="width:100%" type="submit">Continue to secure payment</button><p class="small muted" style="text-align:center">Card, Apple Pay or Google Pay. Processed securely by Stripe.</p></form>';
        hd.showModal();
        $('#pf').addEventListener('submit', function (e) {
          e.preventDefault();
          var v = function (id) { var el = $('#' + id); return el ? el.value.trim() : ''; }, perr = $('#perr'), go = $('#pf button[type=submit]');
          if (!v('p_name') || !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(v('p_email'))) { perr.textContent = 'Please add your name and a valid email.'; return; }
          if (ssl && !v('p_dom')) { perr.textContent = 'Enter the domain the certificate is for.'; return; }
          if (!$('#p_agree').checked) { perr.textContent = 'Please accept the terms.'; return; }
          go.disabled = true; go.textContent = 'One moment…';
          post(PAY, { action: 'hosting_checkout', product: b.dataset.product, interval: state.interval, shown_price: ssl ? m : (y ? m * 10 : m), name: v('p_name'), email: v('p_email'), business: v('p_biz'), domain: v('p_dom'), move_details: v('p_notes'), agree: true })
            .then(function (j) { if (j.url) location.href = j.url; else throw new Error(j.error || 'Checkout could not start'); })
            .catch(function (err) { perr.textContent = err.message; go.disabled = false; go.textContent = 'Try again'; });
        });
      });
    });
    if (location.hash === '#servers') { var sv = $('#servers'); if (sv) setTimeout(function () { sv.scrollIntoView(); }, 50); }

    var wq = new URLSearchParams(location.search).get('welcome');
    if (wq && hd) {
      history.replaceState(null, '', location.pathname);
      hb.innerHTML = '<div class="done"><h2>Setting up your hosting…</h2><div class="skel" style="margin-top:20px"></div></div>'; hd.showModal();
      post(PAY, { action: 'session_status', session_id: wq }).then(function (j) {
        hb.innerHTML = j.paid ? '<div class="done"><h2>You\'re all set.</h2><p>Your order is confirmed and a receipt is on its way to <b>' + esc(j.email || 'your inbox') + '</b>. Sign in to your portal with that email to upload your site or connect your domain.</p><a class="btn go" href="https://websites.datasparktech.com/portal/#hosting">Open my portal</a></div>'
          : '<div class="done"><h2>Payment pending</h2><p>We\'ll email you as soon as it clears.</p></div>';
      }).catch(function (e) { hb.innerHTML = '<div class="done"><h2>Almost there</h2><p>' + esc(e.message) + '</p></div>'; });
    }
  }
  // ---------- bundle: domain + email + hosting (bundle.html) ----------
  var bf = $('#bform');
  if (bf) {
    var bq = null, bTimer = null;
    var bDomain = function () { return $('#b-domain').value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/.*$/, ''); };
    var bAvail = $('#b-avail'), bQuote = $('#b-quote');
    function quote() {
      var d = bDomain(); bq = null; bQuote.hidden = true;
      if (d.indexOf('.') < 1) { bAvail.textContent = 'Type the full name, like yourbusiness.com'; bAvail.className = 'small'; return; }
      bAvail.textContent = 'Checking ' + d + '...'; bAvail.className = 'small muted';
      post(API, { action: 'bundle_quote', domain: d, mailboxes: Number($('#b-boxes').value), hosting_type: $('#b-type').value }).then(function (j) {
        if (bDomain() !== j.domain) return;
        if (!j.available) { bAvail.innerHTML = '<b>' + esc(j.domain) + '</b> is taken. Try another ending, or use our <a href="domain-name-generator.html">name generator</a>.'; bAvail.className = 'small err'; return; }
        bq = j.quote; bAvail.innerHTML = '<b>' + esc(j.domain) + '</b> is available.'; bAvail.className = 'small ok';
        bQuote.innerHTML = '<table class="table"><tr><th>First year</th><th class="num" style="text-align:right">Price</th></tr>' +
          bq.items.map(function (it) { return '<tr><td>' + esc(it.label) + '</td><td class="num" style="text-align:right">' + money(it.amount) + '</td></tr>'; }).join('') +
          '<tr><td>Bundle discount (' + bq.off + '% off year one)</td><td class="num" style="text-align:right;color:var(--go)">-' + money(bq.save) + '</td></tr>' +
          '<tr><td><b>You pay today</b></td><td class="num" style="text-align:right;font-size:18px">' + money(bq.total) + '</td></tr></table>' +
          '<p class="small muted" style="margin:8px 0 0">Then ' + money(bq.renews) + '/year from next year (hosting, email and domain renewal). Cancel hosting or email any time.</p>';
        bQuote.hidden = false;
      }).catch(function (e) { bAvail.textContent = e.message; bAvail.className = 'small err'; });
    }
    var reQuote = function () { clearTimeout(bTimer); bTimer = setTimeout(quote, 500); };
    $('#b-check').addEventListener('click', quote);
    $('#b-domain').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); quote(); } });
    $('#b-domain').addEventListener('change', reQuote);
    $('#b-boxes').addEventListener('change', function () { if (bDomain().indexOf('.') > 0) reQuote(); });
    $('#b-type').addEventListener('change', function () { if (bDomain().indexOf('.') > 0) reQuote(); });
    if (qp.get('q')) { $('#b-domain').value = qp.get('q'); quote(); }
    if (qp.get('cancelled')) { $('#b-msg').textContent = 'Checkout cancelled. No payment was taken.'; }
    bf.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = $('#b-msg'), btn = $('button[type=submit]', bf); msg.textContent = '';
      if (!bq) { msg.textContent = 'Check that your domain is available first.'; quote(); return; }
      if (!$('#b-agree').checked) { msg.textContent = 'Please tick the box to agree to the terms.'; return; }
      btn.disabled = true; btn.textContent = 'Opening secure checkout...';
      post(API, { action: 'bundle_order', domain: bDomain(), mailboxes: Number($('#b-boxes').value), hosting_type: $('#b-type').value, mailbox_names: $('#b-names').value,
        name: $('#b-name').value, business: $('#b-biz').value, email: $('#b-email').value, phone: $('#b-phone').value, agree: true })
        .then(function (j) { location.href = j.url; })
        .catch(function (err) { msg.textContent = err.message; btn.disabled = false; btn.textContent = 'Continue to payment'; });
    });
    // back from Stripe: switch on hosting, register the domain, show progress
    if (qp.get('paid')) {
      var bsid = qp.get('paid'), box = $('#b-paid'), tries2 = 0;
      history.replaceState(null, '', location.pathname);
      bf.hidden = true; box.hidden = false; box.className = 'card';
      box.innerHTML = '<div class="done"><h2>Setting up your bundle…</h2><div class="skel" style="margin-top:20px"></div><p class="small muted">Payment received. Registering your domain and switching on your hosting. Please keep this page open.</p></div>';
      post(PAY, { action: 'session_status', session_id: bsid }).catch(function () {}).then(function () {
        (function poll() {
          post(API, { action: 'confirm_session', session_id: bsid }).then(function (j) {
            if ((j.status === 'processing' || j.status === 'unpaid') && ++tries2 < 15) { setTimeout(poll, 2500); return; }
            var okD = j.status === 'registered';
            box.innerHTML = '<div class="done"><h2>' + (okD ? 'You\'re all set.' : 'Payment received') + '</h2><ul class="ticks">' +
              '<li>' + (okD ? '<b>' + esc(j.domain) + '</b> is registered to you' + (j.expires_on ? ' until ' + esc(fmtDate(j.expires_on)) : '') : esc(j.error || 'Your domain is still registering. We\'ll email you as soon as it\'s done.')) + '</li>' +
              '<li>Your hosting is active. Sign in to your <a href="https://websites.datasparktech.com/portal/#hosting">portal</a> with your email to upload your site or have us build one.</li>' +
              '<li>Our team will email you within one business day to set up your mailboxes.</li></ul>' +
              '<p class="small muted">Your receipt is on its way. Questions? Email <a href="mailto:domains@datasparktech.com">domains@datasparktech.com</a>.</p></div>';
          }).catch(function (e) { box.innerHTML = '<div class="done"><h2>Payment received</h2><p>' + esc(e.message) + '</p><p>Your payment is safe and our team has been notified. We\'ll email you shortly.</p></div>'; });
        })();
      });
    }
  }
})();

// Support ticket form (contact page) -> intake "ticket"
(function () {
  var f = document.getElementById('cform'); if (!f) return;
  var out = f.querySelector('.cmsg');
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!f.reportValidity()) return;
    var btn = f.querySelector('button[type=submit]'); btn.disabled = true; out.textContent = 'Sending...'; out.className = 'cmsg small';
    fetch('https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/intake', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'ticket', site: 'domains', _hp: f._hp.value, name: f.name.value, email: f.email.value, topic: f.topic.value, domain: f.domain.value, message: f.msg.value }) })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j.ok) throw new Error(j.error || 'Could not send.');
        f.innerHTML = '<h2>Message sent</h2><p>Your reference is <b>' + j.ref + '</b>. We\'ve emailed you a copy. ' + (j.urgent ? 'Outages are handled the same day.' : 'A real person will reply within 1 business day.') + '</p>';
      })
      .catch(function (err) { btn.disabled = false; out.className = 'cmsg small err'; out.textContent = err.message + ' You can also email connect@datasparktech.com.'; });
  });
})();

// ---------- domain name generator ----------
(function () {
  var gf = document.getElementById('genform'); if (!gf) return;
  var out = document.getElementById('genres');
  var IDEAS = 'https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/domain-ideas';
  var DOMAINS = 'https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/domains';
  var STOP = ['the', 'and', 'a', 'an', 'of', 'for', 'in', 'my', 'llc', 'inc', 'co', 'company', 'services', 'service'];
  var prices = null;
  fetch(DOMAINS, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"action":"config"}' }).then(function (r) { return r.json(); }).then(function (j) { prices = j.prices; }).catch(function () {});
  var esc2 = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  function ideas(q, city) {
    var words = q.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(function (w) { return w && STOP.indexOf(w) < 0; }).slice(0, 4);
    if (!words.length) return [];
    var base = words.join(''), first = words[0], last = words[words.length - 1], c = (city || '').toLowerCase().replace(/[^a-z]/g, '');
    var names = [base, 'get' + base, base + 'hq', base + 'pro', 'the' + base, base + 'co', base + 'now', base + 'group', base + 'works', 'try' + base];
    if (words.length > 1) names.push(first + last, first + 'and' + last);
    if (c) names.push(base + c, c + base, base + 'tx', first + c);
    else names.push(base + 'tx', base + 'local');
    var seen = {}, list = [];
    names.forEach(function (n) { n = n.slice(0, 40); if (n.length >= 3 && !seen[n]) { seen[n] = 1; list.push(n + '.com'); } });
    list = list.slice(0, 22);
    ['co', 'net', 'us'].forEach(function (t) { list.push(base.slice(0, 40) + '.' + t); });
    if (c) list.push((base + c).slice(0, 40) + '.co');
    return list.slice(0, 30);
  }
  gf.addEventListener('submit', function (e) {
    e.preventDefault();
    var q = document.getElementById('g-q').value.trim(), city = document.getElementById('g-city').checked ? document.getElementById('g-cityname').value.trim() : '';
    var list = ideas(q, city);
    if (!list.length) { out.innerHTML = '<p class="err">Type a few words about your business, like "smith plumbing".</p>'; return; }
    out.innerHTML = '<div class="skel"></div><div class="skel"></div><div class="skel"></div>';
    fetch(IDEAS, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ domains: list, q: q }) })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j.ok) throw new Error(j.error || 'Search failed');
        var avail = j.results.filter(function (r) { return r.available; });
        var taken = j.results.filter(function (r) { return !r.available; });
        var row = function (r) {
          var t = r.domain.slice(r.domain.indexOf('.') + 1), p = prices && prices[t];
          if (!r.available) return '<div class="res"><div><div class="d">' + esc2(r.domain) + '</div><div class="tag">' + (r.premium ? 'Premium name' : 'Taken') + '</div></div><div><span class="taken">' + (r.premium ? 'Ask for a quote' : 'Taken') + '</span></div></div>';
          if (!p) return '';
          var on = window.DSCart && DSCart.has(r.domain);
          return '<div class="res"><div><div class="d">' + esc2(r.domain) + '</div><div class="tag">Available</div></div><div><span class="p">$' + p[0].toFixed(2) + (p[1] !== p[0] ? ' first year<small class="rn">renews $' + p[1].toFixed(2) + '/yr</small>' : '/yr') + '</span> <button class="btn ' + (on ? 'line' : 'go') + ' sm" data-add="' + esc2(r.domain) + '" data-price="' + p[0] + '" data-renew="' + p[1] + '">' + (on ? 'In cart ✓' : 'Add to cart') + '</button></div></div>';
        };
        out.innerHTML = (avail.length ? '<h2 style="font-size:22px;margin:8px 0 12px">' + avail.length + ' available</h2>' + avail.map(row).join('') : '<p>None of these are free. Try different words or add your city.</p>') +
          (taken.length ? '<details style="margin-top:18px"><summary class="small muted">' + taken.length + ' taken</summary>' + taken.map(row).join('') + '</details>' : '');
      })
      .catch(function (err) { out.innerHTML = '<p class="err">' + esc2(err.message) + '</p>'; });
  });
  out.addEventListener('click', function (e) {
    var b = e.target.closest('[data-add]'); if (!b) return;
    var d = b.getAttribute('data-add');
    if (!window.DSCart) return;
    if (DSCart.has(d)) { DSCart.open(); return; }
    DSCart.add(d, Number(b.getAttribute('data-price')), Number(b.getAttribute('data-renew')));
  });
})();
