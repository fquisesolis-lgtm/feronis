/* FERONIS script.js — versión final */
const WSP_NUM = '51965482625';

let usuarioActual  = null;
let productoActual = null;
let tallaActual    = null;
let colorActual    = null;
let carritoLocal   = [];
let currentSlide   = 0;
let totalSlides    = 0;
let autoSlide;

const $   = id => document.getElementById(id);
const fmt = n  => `S/ ${parseFloat(n).toFixed(2)}`;
const off = (p,po) => po>p ? `${Math.round((po-p)/po*100)}% OFF` : '';

async function api(url, opts={}) {
  const res = await fetch(url, { ...opts, headers:{'Content-Type':'application/json',...(opts.headers||{})} });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error||'Error');
  return data;
}

// ── Toast ──────────────────────────────────
function toast(msg, tipo='ok') {
  const t = $('toast');
  t.textContent = msg;
  t.style.background = tipo==='error' ? '#e74c3c' : '#0d0d0d';
  t.classList.add('show');
  clearTimeout(t._t);
  t._t = setTimeout(()=>t.classList.remove('show'), 3000);
}

// ── Modales ────────────────────────────────
function abrirModal(id)  { $(id).style.display='flex'; }
function cerrarModal(id) { $(id).style.display='none'; }
window.addEventListener('click', e =>
  document.querySelectorAll('.modal').forEach(m=>{ if(e.target===m) m.style.display='none'; }));
function switchTab(formId,a,b) {
  document.querySelectorAll('.m-form').forEach(f=>f.classList.remove('active'));
  $(formId).classList.add('active');
  $(a).classList.add('active');
  $(b).classList.remove('active');
}

// ── Navbar scroll ──────────────────────────
window.addEventListener('scroll', ()=>
  document.querySelector('.navbar').classList.toggle('scrolled', window.scrollY>10));

// ══════════════════════════════════════════
//  SECCIONES
// ══════════════════════════════════════════
function mostrarInicio() {
  const hero = document.querySelector('.hero');
  if(hero) hero.style.display='flex';
  $('secOfertas').style.display='block';
  $('secProductos').style.display='block';
  $('secContacto').style.display='none';
  window.scrollTo({top:0,behavior:'smooth'});
}
function mostrarProductos(cat) {
  const hero = document.querySelector('.hero');
  if(hero) hero.style.display='flex';
  $('secOfertas').style.display='block';
  $('secProductos').style.display='block';
  $('secContacto').style.display='none';
  document.querySelectorAll('.cat-btn').forEach(b=>b.classList.toggle('active',b.dataset.cat===cat));
  cargarProductos(cat);
  setTimeout(()=>$('secProductos').scrollIntoView({behavior:'smooth'}),120);
}
function mostrarOfertas() {
  const hero = document.querySelector('.hero');
  if(hero) hero.style.display='flex';
  $('secOfertas').style.display='block';
  $('secProductos').style.display='block';
  $('secContacto').style.display='none';
  setTimeout(()=>$('secOfertas').scrollIntoView({behavior:'smooth'}),120);
}
function irContacto() {
  // Ocultar todas las otras secciones incluido el hero
  const hero = document.querySelector('.hero');
  if(hero) hero.style.display='none';
  $('secOfertas').style.display='none';
  $('secProductos').style.display='none';
  $('secContacto').style.display='block';
  setTimeout(()=>{ window.scrollTo({top:0,behavior:'smooth'}); },50);
}
function mostrarContacto(){ irContacto(); }

// ══════════════════════════════════════════
//  AUTH
// ══════════════════════════════════════════
async function verificarSesion() {
  try { const d=await api('/api/me'); usuarioActual=d.user; }
  catch { usuarioActual=null; }
  actualizarUI();
  if(usuarioActual) await cargarCarrito();
}

function actualizarUI() {
  const dash=$('navDashLink');
  if(usuarioActual) {
    $('userInfo').style.display='flex';
    $('loginBtn').style.display='none';
    $('userName').textContent=usuarioActual.nombre;
    const b=$('userRolBadge');
    b.textContent=usuarioActual.rol;
    b.className=`rol-badge ${usuarioActual.rol}`;
    if(dash) dash.style.display=['admin','vendedor'].includes(usuarioActual.rol)?'block':'none';
  } else {
    $('userInfo').style.display='none';
    $('loginBtn').style.display='block';
    $('cartCount').textContent='0';
    carritoLocal=[];
    if(dash) dash.style.display='none';
  }
}

async function doLogin() {
  const email=$('loginEmail').value.trim();
  const password=$('loginPassword').value;
  $('loginErr').textContent='';
  if(!email||!password){$('loginErr').textContent='Completa todos los campos';return;}
  try {
    const d=await api('/api/login',{method:'POST',body:JSON.stringify({email,password})});
    usuarioActual=d.user; actualizarUI();
    cerrarModal('loginModal');
    await cargarCarrito();
    toast(`¡Bienvenida, ${usuarioActual.nombre}! 👋`);
    // Si quedó un producto pendiente, abrir su modal
    if(productoActual&&productoActual.id) verProducto(productoActual.id);
  } catch(e){$('loginErr').textContent=e.message;}
}

async function doRegister() {
  const nombre=$('regNombre').value.trim();
  const email=$('regEmail').value.trim();
  const password=$('regPwd').value;
  const confirm=$('regPwd2').value;
  $('regErr').textContent='';
  if(!nombre||!email||!password){$('regErr').textContent='Completa todos los campos';return;}
  if(password!==confirm){$('regErr').textContent='Las contraseñas no coinciden';return;}
  if(password.length<6){$('regErr').textContent='Mínimo 6 caracteres';return;}
  try {
    await api('/api/register',{method:'POST',body:JSON.stringify({nombre,email,password})});
    const d=await api('/api/login',{method:'POST',body:JSON.stringify({email,password})});
    usuarioActual=d.user; actualizarUI();
    cerrarModal('loginModal');
    await cargarCarrito();
    toast(`¡Bienvenida, ${usuarioActual.nombre}! 🎉`);
    if(productoActual&&productoActual.id) verProducto(productoActual.id);
  } catch(e){$('regErr').textContent=e.message;}
}

async function logout() {
  await api('/api/logout',{method:'POST'});
  usuarioActual=null; carritoLocal=[];
  actualizarUI(); toast('Sesión cerrada');
}

// ══════════════════════════════════════════
//  CARRUSEL — clic abre modal igual que polo
// ══════════════════════════════════════════
async function initCarrusel() {
  const items=await api('/api/carrusel');
  totalSlides=items.length;
  $('carouselTrack').innerHTML=items.map(it=>`
    <div class="c-slide" onclick="verProducto(${it.id})">
      <img src="/static/images/${it.imagen}"
           onerror="this.src='https://placehold.co/500x600/f0f0f0/999?text=${encodeURIComponent(it.nombre)}'">
      <div class="c-slide-tag">
        ${it.nombre} — ${fmt(it.precio)}
        <span style="margin-left:8px;background:#e74c3c;padding:2px 10px;border-radius:12px;font-size:11px">🛒 Comprar</span>
      </div>
    </div>`).join('');
  $('cDots').innerHTML=items.map((_,i)=>
    `<div class="c-dot ${i===0?'active':''}" onclick="goSlide(${i})"></div>`).join('');
  startAutoSlide();
}

// ══════════════════════════════════════════
//  OFERTAS — clic abre modal igual que polo
// ══════════════════════════════════════════
async function cargarOfertas() {
  const data=await api('/api/ofertas');
  $('ofertasGrid').innerHTML=data.map(o=>`
    <div class="oferta-card" onclick="verProducto(${o.id})">
      <div class="of-img">
        <img src="/static/images/${o.imagen}"
             onerror="this.src='https://placehold.co/80x80/fef0ef/e74c3c?text=OF'">
      </div>
      <div class="of-body">
        <h4>${o.nombre}</h4>
        <div class="of-prices">
          <span class="of-precio">${fmt(o.precio)}</span>
          <span class="of-original">${fmt(o.precio_original)}</span>
        </div>
        <span class="of-badge">${off(o.precio,o.precio_original)}</span>
      </div>
    </div>`).join('');
}

// ══════════════════════════════════════════
//  PRODUCTOS vitrina (polo/leggins/casaca)
// ══════════════════════════════════════════
async function cargarProductos(cat='TODOS') {
  const grid=$('productosGrid');
  grid.innerHTML=`<div style="grid-column:1/-1;text-align:center;padding:40px;color:#aaa">
    <i class="fas fa-spinner fa-spin" style="font-size:28px"></i></div>`;
  const data=await api(`/api/productos?categoria=${cat}`);
  if(!data.length){
    grid.innerHTML='<p style="grid-column:1/-1;text-align:center;color:#aaa;padding:40px">No hay productos.</p>';
    return;
  }
  grid.innerHTML=data.map(p=>`
    <div class="prod-card" onclick="verProducto(${p.id})">
      <div class="prod-img-wrap">
        <img src="/static/images/${p.imagen}"
             onerror="this.src='https://placehold.co/280x280/f7f7f7/aaa?text=${encodeURIComponent(p.nombre)}'">
        <div class="prod-overlay"><span>Ver detalle</span></div>
      </div>
      <div class="prod-body">
        <h3>${p.nombre}</h3>
        <div class="prod-prices">
          <span class="precio-actual">${fmt(p.precio)}</span>
          ${p.precio_original?`<span class="precio-original">${fmt(p.precio_original)}</span>`:''}
        </div>
        ${p.precio_original?`<span class="prod-off">${off(p.precio,p.precio_original)}</span>`:''}
        ${(p.stock!==undefined&&p.stock<=5)?`<span style="font-size:11px;color:#e74c3c;display:block;margin-top:4px">⚠️ Últimas ${p.stock} unidades</span>`:''}
      </div>
    </div>`).join('');
}

// ══════════════════════════════════════════
//  MODAL PRODUCTO — igual para TODOS
// ══════════════════════════════════════════
async function verProducto(id) {
  tallaActual=null; colorActual=null;
  const p=await api(`/api/productos/${id}`);
  productoActual=p;

  $('pdImg').innerHTML=`<img src="/static/images/${p.imagen}"
    onerror="this.src='https://placehold.co/400x400/f7f7f7/aaa?text=${encodeURIComponent(p.nombre)}'">`;
  $('pdCategoria').textContent=p.categoria;
  $('pdNombre').textContent=p.nombre;
  $('pdPrecio').textContent=fmt(p.precio);
  $('pdOriginal').textContent=p.precio_original?fmt(p.precio_original):'';
  $('pdBadge').textContent=p.precio_original?off(p.precio,p.precio_original):'';
  $('pdDesc').textContent=p.descripcion;
  $('pdTallaHint').textContent='— Selecciona una';
  $('pdColorHint').textContent='— Selecciona uno';

  $('pdTallas').innerHTML=(p.tallas||'S,M,L,XL').split(',').map(t=>
    `<button class="talla-btn" onclick="selTalla('${t.trim()}',this)">${t.trim()}</button>`).join('');
  $('pdColores').innerHTML=(p.colores||'#111111,#e74c3c,#3498db').split(',').map(c=>
    `<button class="color-btn" style="background:${c.trim()}" onclick="selColor('${c.trim()}',this)"></button>`).join('');

  // Botón siempre = Agregar al carrito
  const btn=document.querySelector('.btn-agregar');
  btn.innerHTML='<i class="fas fa-shopping-bag"></i> Agregar al Carrito';
  btn.onclick=agregarAlCarrito;
  btn.style.background='';
  btn.disabled=false;

  // WhatsApp con datos del producto
  const wsp=document.querySelector('.btn-wsp');
  if(wsp){
    const msg=`Hola FERONIS! 👋\nQuiero info sobre:\n*${p.nombre}* — ${fmt(p.precio)}`;
    wsp.href=`https://wa.me/${WSP_NUM}?text=${encodeURIComponent(msg)}`;
  }

  $('pdQty').value=1;
  abrirModal('productModal');
}

function selTalla(t,btn){
  tallaActual=t;
  document.querySelectorAll('.talla-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
  $('pdTallaHint').textContent=`— ${t}`;
}
function selColor(c,btn){
  colorActual=c;
  document.querySelectorAll('.color-btn').forEach(b=>b.classList.remove('active'));
  btn.classList.add('active');
  $('pdColorHint').textContent='— ✓ Seleccionado';
}
function cambiarQty(d){
  const inp=$('pdQty');
  inp.value=Math.max(1,Math.min(10,parseInt(inp.value)+d));
}

// ══════════════════════════════════════════
//  AGREGAR AL CARRITO
// ══════════════════════════════════════════
async function agregarAlCarrito() {
  // Si no está logueado → pedir login, guardar producto pendiente
  if(!usuarioActual){
    cerrarModal('productModal');
    abrirModal('loginModal');
    toast('Regístrate o ingresa para comprar 🛍️');
    return;
  }
  if(!tallaActual){ toast('Selecciona una talla','error'); return; }
  if(!colorActual){ toast('Selecciona un color','error'); return; }

  const btn=document.querySelector('.btn-agregar');
  btn.disabled=true;
  btn.innerHTML='<i class="fas fa-spinner fa-spin"></i> Agregando...';

  try {
    await api('/api/carrito',{method:'POST',body:JSON.stringify({
      producto_id:productoActual.id,
      cantidad:parseInt($('pdQty').value),
      talla:tallaActual,
      color:colorActual
    })});
    cerrarModal('productModal');
    await cargarCarrito();
    toast(`✅ ${productoActual.nombre} agregado al carrito`);
  } catch(e){ toast(e.message,'error'); }
  finally{
    btn.disabled=false;
    btn.innerHTML='<i class="fas fa-shopping-bag"></i> Agregar al Carrito';
  }
}

// ══════════════════════════════════════════
//  CARRITO
// ══════════════════════════════════════════
async function cargarCarrito(){
  try{ carritoLocal=await api('/api/carrito'); }
  catch{ carritoLocal=[]; }
  $('cartCount').textContent=carritoLocal.reduce((a,it)=>a+it.cantidad,0);
  renderCarrito();
}

function renderCarrito(){
  const items=$('carritoItems'), resumen=$('cartResumen'), actions=$('cartActions');
  if(!carritoLocal.length){
    items.innerHTML=`<div style="text-align:center;padding:40px;color:#aaa">
      <i class="fas fa-shopping-bag" style="font-size:48px;margin-bottom:16px;display:block"></i>
      Tu carrito está vacío</div>`;
    resumen.innerHTML='';
    actions.innerHTML=`<button class="btn-primary" onclick="cerrarModal('carritoModal');mostrarProductos('TODOS')">Ver productos</button>`;
    return;
  }
  items.innerHTML=carritoLocal.map(it=>`
    <div class="cart-item">
      <img src="/static/images/${it.imagen}"
           onerror="this.src='https://placehold.co/62x62/f7f7f7/aaa?text=+'">
      <div class="cart-item-info">
        <strong>${it.nombre}</strong>
        <span>Talla: ${it.talla} | Color:
          <span style="display:inline-block;width:12px;height:12px;border-radius:50%;
            background:${it.color};vertical-align:middle;border:1px solid #ddd"></span>
          | Cant: ${it.cantidad}
        </span>
      </div>
      <span class="cart-item-price">${fmt(it.precio*it.cantidad)}</span>
      <button class="btn-remove" onclick="eliminarItem(${it.id})"><i class="fas fa-trash-alt"></i></button>
    </div>`).join('');

  const sub=carritoLocal.reduce((a,it)=>a+it.precio*it.cantidad,0);
  const envio=sub>=199?0:15;
  resumen.innerHTML=`
    <div style="display:flex;justify-content:space-between"><span>Subtotal</span><strong>${fmt(sub)}</strong></div>
    <div style="display:flex;justify-content:space-between"><span>Envío</span>
      <strong>${envio===0?'<span style="color:#27ae60">GRATIS 🎉</span>':fmt(envio)}</strong></div>
    ${sub<199?`<div style="font-size:12px;color:#e74c3c;margin-top:4px">Agrega S/${(199-sub).toFixed(2)} más para envío gratis</div>`:''}
    <div class="cart-total"><span>Total a pagar</span><strong style="color:var(--red)">${fmt(sub+envio)}</strong></div>`;
  actions.innerHTML=`
    <button class="btn-ghost" onclick="vaciarCarrito()">Vaciar</button>
    <button class="btn-primary" onclick="irCheckout()"><i class="fas fa-lock"></i> Finalizar Compra</button>`;
}

async function eliminarItem(cid){
  await api(`/api/carrito/${cid}`,{method:'DELETE'});
  await cargarCarrito();
}
async function vaciarCarrito(){
  if(!confirm('¿Vaciar el carrito?')) return;
  await api('/api/carrito/vaciar',{method:'DELETE'});
  await cargarCarrito(); toast('Carrito vaciado');
}
function irCheckout(){
  if(!carritoLocal.length){ toast('Tu carrito está vacío','error'); return; }
  const sub=carritoLocal.reduce((a,it)=>a+it.precio*it.cantidad,0);
  const envio=sub>=199?0:15;
  $('chkResumen').innerHTML=
    carritoLocal.map(it=>`
      <div style="display:flex;justify-content:space-between">
        <span>${it.nombre} ×${it.cantidad}</span><strong>${fmt(it.precio*it.cantidad)}</strong>
      </div>`).join('')+
    `<hr>
     <div style="display:flex;justify-content:space-between">
       <span>Envío</span><strong>${envio===0?'GRATIS':fmt(envio)}</strong>
     </div>
     <div style="display:flex;justify-content:space-between;font-size:16px;font-weight:700;margin-top:4px">
       <span>Total</span><strong style="color:var(--red)">${fmt(sub+envio)}</strong>
     </div>`;
  cerrarModal('carritoModal');
  abrirModal('checkoutModal');
}
async function confirmarCompra(){
  const dir=$('chkDir').value.trim();
  const tel=$('chkTel').value.trim();
  if(!dir){ toast('Ingresa tu dirección','error'); return; }
  if(!tel){ toast('Ingresa tu teléfono','error'); return; }
  const sub=carritoLocal.reduce((a,it)=>a+it.precio*it.cantidad,0);
  const envio=sub>=199?0:15;
  try{
    await api('/api/pedidos',{method:'POST',body:JSON.stringify({
      items:carritoLocal, total:sub+envio,
      direccion:`${dir} | Tel:${tel} | Pago:${$('chkPago').value}`
    })});
    carritoLocal=[]; $('cartCount').textContent='0';
    cerrarModal('checkoutModal');
    abrirModal('exitoModal');
  } catch(e){ toast(e.message,'error'); }
}

// ══════════════════════════════════════════
//  PEDIDOS
// ══════════════════════════════════════════
async function verPedidos(){
  if(!usuarioActual){ abrirModal('loginModal'); toast('Ingresa para ver tus pedidos'); return; }
  const data=await api('/api/pedidos');
  $('pedidosList').innerHTML=!data.length
    ? `<div style="text-align:center;padding:40px;color:#aaa">
         <i class="fas fa-box-open" style="font-size:48px;margin-bottom:16px;display:block"></i>
         Aún no tienes pedidos.</div>`
    : data.map(p=>`
        <div class="pedido-card">
          <h4>Pedido #${p.id}
            <span class="estado-badge estado-${p.estado}">${p.estado}</span>
            <span style="margin-left:auto;color:var(--red);font-family:'Oswald',sans-serif">${fmt(p.total)}</span>
          </h4>
          <p><i class="fas fa-calendar" style="margin-right:6px"></i>${p.fecha}</p>
          <p><i class="fas fa-map-marker-alt" style="margin-right:6px"></i>${p.direccion||'—'}</p>
        </div>`).join('');
  abrirModal('pedidosModal');
}

// ══════════════════════════════════════════
//  CONTACTO
// ══════════════════════════════════════════
async function enviarContacto(){
  const nombre=$('cNombre').value.trim();
  const email=$('cEmail').value.trim();
  const motivo=$('cMotivo').value;
  const mensaje=$('cMensaje').value.trim();
  if(!nombre||!email||!mensaje){ toast('Completa todos los campos','error'); return; }
  const btn=document.querySelector('.section-contacto .btn-primary');
  btn.disabled=true;
  btn.innerHTML='<i class="fas fa-spinner fa-spin"></i> Enviando...';
  try{
    await api('/api/contacto',{method:'POST',body:JSON.stringify({nombre,email,motivo,mensaje})});
    $('msgEnviado').style.display='block';
    $('cNombre').value=$('cEmail').value=$('cMensaje').value='';
    $('cMotivo').value='';
    setTimeout(()=>$('msgEnviado').style.display='none',4000);
    toast('✅ Mensaje enviado. Te responderemos pronto.');
  } catch{ toast('Error. Escríbenos por WhatsApp','error'); }
  finally{
    btn.disabled=false;
    btn.innerHTML='<i class="fas fa-paper-plane"></i> Enviar mensaje';
  }
}

// ══════════════════════════════════════════
//  CAROUSEL helpers
// ══════════════════════════════════════════
function goSlide(n){
  currentSlide=(n+totalSlides)%totalSlides;
  $('carouselTrack').style.transform=`translateX(-${currentSlide*100}%)`;
  document.querySelectorAll('.c-dot').forEach((d,i)=>d.classList.toggle('active',i===currentSlide));
}
function nextSlide(){ goSlide(currentSlide+1); }
function prevSlide(){ goSlide(currentSlide-1); }
function startAutoSlide(){
  clearInterval(autoSlide);
  autoSlide=setInterval(nextSlide,4500);
}

// ══════════════════════════════════════════
//  INIT
// ══════════════════════════════════════════
document.addEventListener('DOMContentLoaded', async ()=>{
  await verificarSesion();
  await Promise.all([initCarrusel(), cargarOfertas(), cargarProductos('TODOS')]);
});
