const engine = new Worker('/engine.js');
const pending = new Map();
const originalFetch = window.fetch.bind(window);
let sequence = 0;
const failed = () => {
  const label = document.getElementById('boot');
  if (label) label.textContent = 'Falha ao iniciar o simulador. Atualize a página para tentar novamente.';
};
engine.onerror = failed;
engine.onmessage = ({data}) => {
  if (data.failed) return failed();
  if (data.ready) {
    const script = document.createElement('script');
    script.src = '/static/console.js';
    document.body.append(script);
    return;
  }
  const resolve = pending.get(data.id);
  pending.delete(data.id);
  if (resolve) resolve(new Response(data.body,{status:data.status,headers:{'Content-Type':'application/json'}}));
};
window.fetch = (input,init={}) => {
  const url = new URL(input instanceof Request ? input.url : input,location.href);
  if (url.origin !== location.origin || !url.pathname.startsWith('/api/')) return originalFetch(input,init);
  return new Promise(resolve => {
    const id = ++sequence;
    pending.set(id,resolve);
    engine.postMessage({id,method:init.method || 'GET',path:url.pathname+url.search,body:init.body || ''});
  });
};
const note = document.createElement('p');
note.textContent = 'Demonstração no navegador · Respostas pelos registros do pedido. O Ollama funciona na versão local. Os pareceres desta sessão são apagados ao atualizar a página.';
const observer = new MutationObserver(() => {
  const header = document.querySelector('.topline');
  if (header && !note.isConnected) header.after(note);
  const docs = document.querySelector('footer a[href="/docs"]');
  if (docs) docs.href = 'https://github.com/itslucasmiranda/youshop-sentinel-ai/blob/main/docs/trustgraph.md';
});
observer.observe(document.getElementById('app'),{subtree:true,childList:true});
