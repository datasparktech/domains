/* DataSpark Domains: menu, domain search, checkout */
(function () {
  var API = 'https://toptsrkvtjckqjeiplfa.supabase.co/functions/v1/domains';
  var PPID = 'BAAkMbWyb55BOF1aZVyKmg-UzThlG2z4oXbynnFE8I3Nv8kIrOktmudjQtUCPS-1alrFNoOhV7dGWownvI';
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
        var right = r.available ? '<span class="p">' + money(r.price) + '/yr</span> <button class="btn go sm" data-buy="' + esc(r.domain) + '" data-price="' + r.price + '">Add to cart</button>'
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
    res.addEventListener('click', function (e) { var b = e.target.closest('[data-buy]'); if (b) openCheckout(b.getAttribute('data-buy'), Number(b.getAttribute('data-price'))); });
  }

  // contact page prefill
  var topic = new URLSearchParams(location.search);
  var cm = $('#c-msg'); if (cm && topic.get('domain')) cm.value = 'I\'d like a quote for ' + topic.get('domain') + '.';

  var co = $('#co'); var ppLoaded = null;
  if (co) $('.x', co).addEventListener('click', function () { co.close(); });
  function loadPP() {
    if (ppLoaded) return ppLoaded;
    ppLoaded = new Promise(function (ok, bad) { var s = document.createElement('script'); s.src = 'https://www.paypal.com/sdk/js?client-id=' + PPID + '&currency=USD&components=buttons&enable-funding=venmo&disable-funding=paylater'; s.onload = ok; s.onerror = bad; document.head.appendChild(s); });
    return ppLoaded;
  }

  function openCheckout(domain, price) {
    var body = $('#coBody');
    body.innerHTML =
      '<h2 id="coT">' + esc(domain) + '</h2><div class="muted small">' + money(price) + ' per year · free WHOIS privacy · non-refundable once registered</div>' +
      '<form id="cf" novalidate>' +
      '<div class="f2"><div><label for="f_name">Full name</label><input id="f_name" type="text" autocomplete="name" required></div>' +
      '<div><label for="f_email">Email</label><input id="f_email" type="email" autocomplete="email" required></div></div>' +
      '<div class="f2"><div><label for="f_phone">Phone</label><input id="f_phone" type="tel" autocomplete="tel" required></div>' +
      '<div><label for="f_org">Business name (optional)</label><input id="f_org" type="text" autocomplete="organization"></div></div>' +
      '<label for="f_l1">Street address</label><input id="f_l1" type="text" autocomplete="address-line1" required>' +
      '<div class="f2"><div><label for="f_city">City</label><input id="f_city" type="text" autocomplete="address-level2" required></div>' +
      '<div class="f2" style="gap:8px"><div><label for="f_state">State</label><input id="f_state" type="text" autocomplete="address-level1" required></div><div><label for="f_zip">ZIP</label><input id="f_zip" type="text" autocomplete="postal-code" required></div></div></div>' +
      '<p class="small muted" style="margin:6px 0 0">Registries require the owner\'s details. Privacy keeps them out of public WHOIS.</p>' +
      '<label for="f_years">Register for</label><select id="f_years">' + [1, 2, 3, 5].map(function (y) { return '<option value="' + y + '">' + y + ' year' + (y > 1 ? 's' : '') + ' - ' + money(price * y) + '</option>'; }).join('') + '</select>' +
      '<div class="addon"><label><input type="checkbox" id="f_mail"> Add business email (billed monthly, free setup)</label>' +
      '<div class="row" id="mailrow" hidden><select id="f_prov" aria-label="Email provider">' + Object.keys(EMAIL).map(function (k) { return '<option value="' + k + '">' + EMAIL[k][0] + ' - $' + EMAIL[k][1] + '/user/mo</option>'; }).join('') + '</select>' +
      '<select id="f_users" aria-label="Mailboxes">' + [1, 2, 3, 4, 5, 10].map(function (n) { return '<option>' + n + '</option>'; }).join('') + '</select></div>' +
      '<div class="small muted" id="mailnote" hidden style="margin-top:6px">Not charged today. We\'ll email you to set it up, then bill monthly.</div></div>' +
      '<label class="check"><input type="checkbox" id="f_agree" required> <span>I agree to the <a href="terms.html" target="_blank">domain terms</a> and <a href="refund-policy.html" target="_blank">refund policy</a>, including that domain registrations are non-refundable.</span></label>' +
      '<div class="total"><span>Due today</span><span id="tot">' + money(price) + '</span></div>' +
      '<p class="err" id="cerr" role="alert"></p><div id="pp"></div></form>';
    co.showModal();
    var yrs = $('#f_years'), tot = $('#tot');
    yrs.onchange = function () { tot.textContent = money(price * Number(yrs.value)); };
    $('#f_mail').onchange = function () { $('#mailrow').hidden = $('#mailnote').hidden = !this.checked; };
    function collect() {
      var v = function (id) { return $('#' + id).value.trim(); };
      var f = { name: v('f_name'), email: v('f_email'), phone: v('f_phone'), address: { org: v('f_org'), line1: v('f_l1'), city: v('f_city'), state: v('f_state'), zip: v('f_zip'), country: 'US' } };
      if (!f.name || !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(f.email) || f.phone.replace(/\D/g, '').length < 10 || !f.address.line1 || !f.address.city || !f.address.state || !f.address.zip) return { err: 'Please fill in your name, email, phone and full address.' };
      if (!$('#f_agree').checked) return { err: 'Please accept the domain terms and refund policy.' };
      f.domain = domain; f.years = Number(yrs.value); f.agree = true;
      f.addons = $('#f_mail').checked ? [{ provider: $('#f_prov').value, users: Number($('#f_users').value) }] : [];
      return f;
    }
    var cerr = $('#cerr');
    loadPP().then(function () {
      window.paypal.Buttons({
        style: { layout: 'vertical', shape: 'rect', label: 'pay', height: 45 },
        onClick: function (d, actions) { var f = collect(); if (f.err) { cerr.textContent = f.err; return actions.reject(); } cerr.textContent = ''; return actions.resolve(); },
        createOrder: function () { return call(Object.assign({ action: 'create_order' }, collect())).then(function (j) { return j.paypal_order_id; }).catch(function (e) { cerr.textContent = e.message; throw e; }); },
        onApprove: function (data) {
          body.innerHTML = '<div class="done"><h2>Registering ' + esc(domain) + '…</h2><div class="skel" style="margin-top:20px"></div><p class="small muted">This takes a few seconds. Please keep this window open.</p></div>';
          return call({ action: 'capture_order', paypal_order_id: data.orderID }).then(function (j) {
            body.innerHTML = '<div class="done"><h2>' + esc(j.domain) + ' is yours.</h2><p>Your receipt is on its way' + (j.expires_on ? ', and it\'s registered until <b>' + esc(new Date(j.expires_on + 'T12:00:00').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })) + '</b>' : '') + '.</p><p>Need a website on it? <a href="websites.html">Our simple sites start at $99</a>, and we connect the domain for free.</p><button class="btn" onclick="this.closest(\'dialog\').close()">Done</button></div>';
          }).catch(function (e) { body.innerHTML = '<div class="done"><h2>Something went wrong</h2><p class="err">' + esc(e.message) + '</p><p>Email <a href="mailto:domains@datasparktech.com">domains@datasparktech.com</a> and we\'ll sort it out.</p></div>'; });
        },
        onError: function () { cerr.textContent = 'The payment didn\'t go through. Please try again.'; }
      }).render('#pp');
    }).catch(function () { cerr.textContent = 'Payments failed to load. Please refresh and try again.'; });
  }
})();
