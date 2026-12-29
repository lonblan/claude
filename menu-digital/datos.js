/* Datos compartidos del menú digital (menú de clientes y panel del dueño).
   Productos, precios, IVA y stock inicial tomados de "Plaza Cafe POS_2.html".
   Ese archivo original no se modifica.

   Con Firebase:
   - menu/estado: menú, inventario, promociones y contador. Solo el dueño lo escribe.
   - pedidos/{id}: un documento por pedido. El cliente solo crea; el dueño lista y cambia.
   Sin Firebase todo se guarda en localStorage (un solo navegador). */

const KEY_MENU = 'plazacafe-menu-v1';
const MODO = window.MODO || 'cliente';   // 'cliente' | 'dueno'

const ESTADOS = {
  nuevo:      {txt:'Recibido',       cls:'warn'},
  preparando: {txt:'En preparación', cls:'warn'},
  listo:      {txt:'Listo',          cls:'ok'},
  entregado:  {txt:'Entregado',      cls:'ok'},
  cobrado:    {txt:'Cobrado',        cls:'off'},
  cancelado:  {txt:'Cancelado',      cls:'bad'}
};
const SIGUIENTE = {nuevo:'preparando', preparando:'listo', listo:'entregado', entregado:'cobrado'};
const SIG_TXT = {preparando:'Preparar', listo:'Marcar listo', entregado:'Entregado', cobrado:'Cobrar'};

const COP = new Intl.NumberFormat('es-CO', {style:'currency', currency:'COP', maximumFractionDigits:0});
const money = n => COP.format(Math.round(n || 0));
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const hora = iso => new Date(iso).toLocaleTimeString('es-CO', {hour:'2-digit', minute:'2-digit'});
const diaStr = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;

const P = (codigo, nombre, categoria, precio, stock, stockMin) => ({
  codigo, nombre, categoria, precio, descripcion:'', activo:true,
  controlaStock: stock != null, stock: stock ?? 0, stockMin: stockMin ?? 5
});

function semilla(){
  return {
    cfg:{
      negocio:'Plaza Café',
      direccion:'Calle 33 B Nº 20-03 C.C. Fundadores Local 328',
      telefono:'555 567 890 · Móvil 300 203 0172',
      impuestoNombre:'IVA', impuesto:19, preciosIncluyen:false,
      mensaje:'¡GRACIAS POR SU COMPRA!',
      mesas:10, pin:'1234', urlMenu:''
    },
    productos:[
      P('CAF-001','Tinto','Cafés',2500),
      P('CAF-002','Americano','Cafés',4000),
      P('CAF-003','Capuchino','Cafés',6000),
      P('CAF-004','Latte','Cafés',6500),
      P('CAF-005','Mocaccino','Cafés',7000),
      P('CAF-006','Café especial de origen (V60)','Cafés',8000),
      P('CAF-007','Chocolate caliente','Cafés',5500),
      P('FRI-001','Cold brew','Bebidas frías',7500),
      P('FRI-002','Frappé de café','Bebidas frías',9000),
      P('FRI-003','Limonada de coco','Bebidas frías',8000),
      P('FRI-004','Agua 600 ml','Bebidas frías',3000,24,6),
      P('FRI-005','Coca Cola 400 ml','Bebidas frías',4000,24,6),
      P('POS-001','Cheesecake de maracuyá','Tartas y postres',9500,8,3),
      P('POS-002','Torta de chocolate','Tartas y postres',8500,8,3),
      P('POS-003','Tarta de manzana','Tartas y postres',8000,8,3),
      P('POS-004','Brownie','Tartas y postres',5000,12,4),
      P('PAN-001','Pandebono','Panadería',2500),
      P('PAN-002','Croissant','Panadería',5000),
      P('COC-001','Carajillo','Coctelería',14000),
      P('COC-002','Espresso martini','Coctelería',18000),
      P('COC-003','Mojito','Coctelería',16000)
    ],
    promociones:[],
    pedidos:[],
    movimientos:[],
    contador:0
  };
}

/* ---------- Estado local (caché) ---------- */
let ESTADO = null;
const oyentes = [];
const FB = {db:null, doc:null, listo:Promise.resolve(), sync:{}, escuchas:{}, duenoPedidos:null};

function estadoLocal(){
  try{
    const d = JSON.parse(localStorage.getItem(KEY_MENU));
    if (d && d.cfg && Array.isArray(d.productos)) return d;
  }catch(e){}
  return null;
}
function guardarLocal(){ localStorage.setItem(KEY_MENU, JSON.stringify(ESTADO)); }
function avisar(){ oyentes.forEach(f => f()); }
function alCambiar(fn){
  oyentes.push(fn);
  addEventListener('storage', e => { if (e.key === KEY_MENU && !FB.db){ ESTADO = null; fn(); } });
}
function leerEstado(){
  if (ESTADO) return ESTADO;
  ESTADO = estadoLocal() || semilla();
  if (!Array.isArray(ESTADO.pedidos)) ESTADO.pedidos = [];
  guardarLocal();
  return ESTADO;
}
function errorNube(e){
  console.error(e);
  toast('Problema con la nube: ' + (e && (e.code || e.message) || 'desconocido'), true);
}

/* ---------- Guardar ---------- */
function guardarEstado(E){
  ESTADO = E;
  if (!FB.db){
    if (E.pedidos.length > 500) E.pedidos = E.pedidos.slice(-500);
    guardarLocal();
    return;
  }
  guardarLocal();
  const {pedidos, contador, ...resto} = E;   // el contador lo maneja la transacción del cliente
  FB.doc.set({...resto, pedidos: firebase.firestore.FieldValue.delete()}, {merge:true}).catch(errorNube);
  for (const p of E.pedidos){
    const k = JSON.stringify(p);
    if (FB.sync[p.id] !== k){
      FB.sync[p.id] = k;
      FB.db.collection('pedidos').doc(p.id).set(p).catch(errorNube);
    }
  }
}

/* ---------- Nube ---------- */
function iniciarNube(){
  const cfg = window.FIREBASE_CONFIG;
  if (!cfg || !cfg.apiKey || typeof firebase === 'undefined') return false;
  if (!firebase.apps.length) firebase.initializeApp(cfg);
  FB.db = firebase.firestore();
  FB.doc = FB.db.collection('menu').doc('estado');
  FB.doc.onSnapshot(snap => {
    if (!snap.exists){
      if (MODO === 'dueno'){ const s = semilla(); delete s.pedidos; FB.doc.set(s).catch(errorNube); }
      return;
    }
    const d = snap.data();
    if (!d || !d.cfg) return;
    delete d.pedidos;
    ESTADO = {...d, pedidos: ESTADO ? ESTADO.pedidos : []};
    guardarLocal();
    avisar();
  }, errorNube);
  if (MODO === 'cliente' && typeof firebase.auth === 'function'){
    FB.listo = firebase.auth().signInAnonymously().catch(errorNube);
  }
  return true;
}

/* Dueño: escucha todos los pedidos (requiere sesión de dueño). */
function escucharPedidosDueno(){
  if (!FB.db || FB.duenoPedidos) return;
  FB.duenoPedidos = FB.db.collection('pedidos').onSnapshot(snap => {
    const lista = snap.docs.map(d => d.data());
    FB.sync = {};
    for (const p of lista) FB.sync[p.id] = JSON.stringify(p);
    ESTADO = {...leerEstado(), pedidos: lista};
    guardarLocal();
    avisar();
  }, errorNube);
}

/* Cliente: sigue el estado de un pedido propio (cada uno tiene su propio documento). */
function escucharPedido(id){
  if (!FB.db || FB.escuchas[id]) return;
  FB.escuchas[id] = FB.db.collection('pedidos').doc(id).onSnapshot(s => {
    if (!s.exists) return;
    const p = s.data();
    const E = leerEstado();
    const i = E.pedidos.findIndex(x => x.id === id);
    if (i >= 0) E.pedidos[i] = p; else E.pedidos.push(p);
    guardarLocal();
    avisar();
  }, () => {});
}

/* ---------- Totales y promociones ---------- */
function calcularTotales(items, promo, cfg){
  const bruto = items.reduce((a, i) => a + i.precio * i.q, 0);
  let desc = 0;
  if (promo){
    const base = promo.codigo
      ? items.filter(i => i.codigo === promo.codigo).reduce((a, i) => a + i.precio * i.q, 0)
      : bruto;
    desc = promo.tipo === 'porcentaje' ? Math.round(base * promo.valor / 100) : Math.min(base, promo.valor);
  }
  const neto = bruto - desc;
  const t = (+cfg.impuesto || 0) / 100;
  let subtotal, impuesto, total;
  if (cfg.preciosIncluyen){ total = neto; subtotal = Math.round(neto / (1 + t)); impuesto = neto - subtotal; }
  else { subtotal = neto; impuesto = Math.round(neto * t); total = neto + impuesto; }
  return {bruto, desc, subtotal, impuesto, total};
}

/* Se aplica la promoción activa que más descuento dé al pedido. */
function mejorPromo(items, promos, cfg){
  let mejor = null, mejorDesc = 0;
  for (const p of promos){
    if (!p.activa) continue;
    if (p.codigo && !items.some(i => i.codigo === p.codigo)) continue;
    const d = calcularTotales(items, p, cfg).desc;
    if (d > mejorDesc){ mejorDesc = d; mejor = p; }
  }
  return mejor;
}

function movimiento(E, codigo, tipo, q, ref){
  E.movimientos.push({fecha:new Date().toISOString(), codigo, tipo, q, ref:ref || ''});
  if (E.movimientos.length > 500) E.movimientos = E.movimientos.slice(-500);
}

/* ---------- Pedidos ---------- */
/* Valida el carrito contra el menú y arma el pedido. No descuenta stock:
   eso ocurre cuando el dueño pasa el pedido a "Preparar". */
function construirPedido(E, mesa, lineas, nota, numero, id){
  const items = lineas.map(l => {
    const p = E.productos.find(x => x.codigo === l.codigo);
    if (!p || !p.activo) throw new Error('Uno de los productos ya no está disponible');
    if (p.controlaStock && p.stock < l.q) throw new Error(`Sin stock suficiente de ${p.nombre} (quedan ${Math.max(0, p.stock)})`);
    return {codigo:p.codigo, nombre:p.nombre, precio:p.precio, q:l.q, nota:l.nota || ''};
  });
  if (!items.length) throw new Error('El pedido está vacío');
  const promo = mejorPromo(items, E.promociones, E.cfg);
  return {
    id, numero, mesa, items, nota: nota || '', promo: promo ? promo.titulo : '',
    ...calcularTotales(items, promo, E.cfg),
    estado:'nuevo', creado:new Date().toISOString(), stockDescontado:false
  };
}

/* Envía un pedido desde el menú del cliente. */
async function enviarPedido(lineas, mesa, nota){
  if (FB.db) return enviarPedidoNube(lineas, mesa, nota);
  const E = leerEstado();
  const numero = E.contador + 1;
  const p = construirPedido(E, mesa, lineas, nota, numero, 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
  E.contador = numero;
  E.pedidos.push(p);
  guardarEstado(E);
  return p;
}

async function enviarPedidoNube(lineas, mesa, nota){
  await FB.listo;
  const estadoRef = FB.db.collection('menu').doc('estado');
  const pedidoRef = FB.db.collection('pedidos').doc();
  const pedido = await FB.db.runTransaction(async tx => {
    const snap = await tx.get(estadoRef);
    const d = snap.data();
    const numero = (d.contador || 0) + 1;
    const p = construirPedido(d, mesa, lineas, nota, numero, pedidoRef.id);
    tx.update(estadoRef, {contador: numero});
    tx.set(pedidoRef, p);
    return p;
  });
  escucharPedido(pedido.id);
  return pedido;
}

/* Cambia el estado. Al preparar descuenta stock; al cancelar lo devuelve si ya se había descontado. */
function cambiarEstado(E, id, nuevo){
  const p = E.pedidos.find(x => x.id === id);
  if (!p) return;
  if (nuevo === 'preparando' && !p.stockDescontado){
    for (const it of p.items){
      const prod = E.productos.find(x => x.codigo === it.codigo);
      if (prod && prod.controlaStock){ prod.stock -= it.q; movimiento(E, prod.codigo, 'venta', -it.q, 'Pedido #' + p.numero); }
    }
    p.stockDescontado = true;
  }
  if (nuevo === 'cancelado' && p.stockDescontado){
    for (const it of p.items){
      const prod = E.productos.find(x => x.codigo === it.codigo);
      if (prod && prod.controlaStock){ prod.stock += it.q; movimiento(E, prod.codigo, 'anulado', it.q, 'Pedido #' + p.numero); }
    }
    p.stockDescontado = false;
  }
  p.estado = nuevo;
}

/* ---------- Imágenes de ejemplo ---------- */
/* Si el dueño pone una URL en p.imagen, esa imagen tiene prioridad. */
const COLORES_CAT = {'Cafés':'#7A4A2B','Bebidas frías':'#2E7D9A','Tartas y postres':'#B8577A','Panadería':'#C98A2E','Coctelería':'#5B4B8A'};
function imagenProducto(p){
  if (p.imagen) return p.imagen;
  const bg = COLORES_CAT[p.categoria] || '#1D6A4F';
  const ini = esc(String(p.nombre).split(' ').slice(0, 2).map(w => w[0] || '').join('').toUpperCase());
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${bg}"/><stop offset="1" stop-color="#1B211D"/></linearGradient></defs><rect width="400" height="300" fill="url(#g)"/><circle cx="200" cy="120" r="74" fill="#fff" fill-opacity=".14"/><circle cx="200" cy="120" r="50" fill="#fff" fill-opacity=".18"/><text x="200" y="138" font-family="Georgia,serif" font-size="52" font-weight="700" text-anchor="middle" fill="#fff">${ini}</text><text x="200" y="244" font-family="Arial,sans-serif" font-size="20" text-anchor="middle" fill="#fff">${esc(p.nombre)}</text><text x="200" y="272" font-family="Arial,sans-serif" font-size="13" text-anchor="middle" fill="#fff" fill-opacity=".65">Imagen de ejemplo</text></svg>`;
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

function toast(msg, err){
  let c = document.getElementById('toast');
  if (!c){ c = document.createElement('div'); c.id = 'toast'; document.body.appendChild(c); }
  const t = document.createElement('div');
  t.className = 'toast' + (err ? ' err' : '');
  t.textContent = msg;
  c.appendChild(t);
  setTimeout(() => t.remove(), 3200);
}

iniciarNube();
