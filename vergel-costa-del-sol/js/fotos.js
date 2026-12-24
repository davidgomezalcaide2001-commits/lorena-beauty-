/* Fotos del trabajo en el presupuesto.
   En el móvil se comparten a WhatsApp junto con el mensaje (Web Share API).
   Donde no se puede, se abre WhatsApp con el mensaje y se avisa de adjuntarlas. */
(function () {
  'use strict';
  var MAX = 6, LADO = 1600;
  var input = document.getElementById('fotos'), lista = document.getElementById('thumbs'),
      drop = document.getElementById('fdrop'), aviso = document.getElementById('werr');
  if (!input) return;
  var fotos = []; // { file, url }
  var es = function () { return document.documentElement.lang !== 'en'; };

  function reajustar() {
    var v = document.getElementById('sview'), act = document.querySelectorAll('#steps .st');
    var paso = act[act.length - 1];
    if (v && paso && !paso.inert) v.style.height = paso.offsetHeight + 'px';
  }

  // reduce cada foto a 1600 px en JPEG para que se envíe rápido
  function comprimir(file) {
    return new Promise(function (ok) {
      if (!/^image\//.test(file.type)) return ok(null);
      var img = new Image(), url = URL.createObjectURL(file);
      img.onload = function () {
        var k = Math.min(1, LADO / Math.max(img.width, img.height));
        var c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        c.toBlob(function (b) {
          if (!b) return ok(file);
          ok(new File([b], 'foto-' + (fotos.length + 1) + '.jpg', { type: 'image/jpeg' }));
        }, 'image/jpeg', .82);
      };
      img.onerror = function () { URL.revokeObjectURL(url); ok(file); };
      img.src = url;
    });
  }

  function pintar() {
    lista.innerHTML = fotos.map(function (f, i) {
      return '<li><img src="' + f.url + '" alt=""><button type="button" data-i="' + i + '" aria-label="' + (es() ? 'Quitar foto ' : 'Remove photo ') + (i + 1) + '">×</button></li>';
    }).join('');
    drop.classList.toggle('full', fotos.length >= MAX);
    var b = drop.querySelector('b');
    if (fotos.length) b.textContent = (es() ? 'Añadir más fotos' : 'Add more photos') + ' (' + fotos.length + '/' + MAX + ')';
    else b.textContent = es() ? 'Añadir fotos' : 'Add photos';
    reajustar();
  }

  input.addEventListener('change', function () {
    var nuevas = [].slice.call(input.files || []).slice(0, MAX - fotos.length);
    input.value = '';
    Promise.all(nuevas.map(comprimir)).then(function (fs) {
      fs.forEach(function (f) { if (f) fotos.push({ file: f, url: URL.createObjectURL(f) }); });
      pintar();
    });
  });
  lista.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-i]'); if (!b) return;
    var f = fotos.splice(+b.dataset.i, 1)[0]; if (f) URL.revokeObjectURL(f.url);
    pintar();
  });

  function ok(txt) { aviso.innerHTML = '<span class="okmsg">' + txt + '</span>'; reajustar(); }

  window.VergelEnviar = function (msg, enlace) {
    var files = fotos.map(function (f) { return f.file; });
    if (!files.length) { window.open(enlace, '_blank', 'noopener'); return ok(es() ? 'Listo. Se ha abierto WhatsApp con tu mensaje: solo tienes que darle a enviar.' : 'Done. WhatsApp has opened with your message: just hit send.'); }
    // algunos móviles no pasan el texto junto a las fotos: lo dejamos copiado por si acaso
    if (navigator.clipboard) navigator.clipboard.writeText(msg).catch(function () {});
    if (navigator.canShare && navigator.canShare({ files: files })) {
      navigator.share({ files: files, text: msg }).then(function () {
        ok(es() ? 'Listo. Elige WhatsApp y envía. Si el texto no aparece, está copiado: pégalo en el chat.' : 'Done. Choose WhatsApp and send. If the text is missing, it is copied: paste it in the chat.');
      }).catch(function (err) {
        if (err && err.name === 'AbortError') return;
        window.open(enlace, '_blank', 'noopener');
        ok(es() ? 'Se ha abierto WhatsApp con tu mensaje. Adjunta las fotos en el chat con el clip 📎.' : 'WhatsApp has opened with your message. Attach the photos in the chat with the clip 📎.');
      });
    } else {
      window.open(enlace, '_blank', 'noopener');
      ok(es() ? 'Se ha abierto WhatsApp con tu mensaje. Adjunta las ' + files.length + ' fotos en el chat con el clip 📎.' : 'WhatsApp has opened with your message. Attach the ' + files.length + ' photos in the chat with the clip 📎.');
    }
  };
})();

// el enlace «Pedir presupuesto» del chat cierra el chat y lleva al formulario
document.addEventListener('click', function (e) {
  var a = e.target.closest('#mjc a.go[href="#presupuesto"]'); if (!a) return;
  var x = document.querySelector('#mjc header button'); if (x) x.click();
});
