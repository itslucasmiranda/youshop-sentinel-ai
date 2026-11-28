async function start() {
  importScripts('/runtime/pyodide.js');
  const py = await loadPyodide({indexURL: '/runtime/'});
  await py.loadPackage(['sqlite3','pydantic','anyio','idna','ssl']);
  const zip = await fetch('/sentinel.zip');
  py.unpackArchive(await zip.arrayBuffer(), 'zip', {extractDir:'/app'});
  py.runPython("import sys; sys.path.insert(0, '/app')");
  await py.runPythonAsync(await (await fetch('/bridge.py')).text());
  return py.globals.get('call_api');
}

const engine = start();
engine.then(() => postMessage({ready:true})).catch(e => {
  console.error(e); postMessage({failed:true});
});
let queue = Promise.resolve();
onmessage = ({data}) => {
  queue = queue.then(async () => {
    try {
      const call = await engine;
      const result = JSON.parse(await call(data.method,data.path,data.body));
      postMessage({id:data.id,...result});
    } catch(e) {
      console.error(e);
      postMessage({id:data.id,status:500,body:JSON.stringify({detail:'Falha na consulta da demonstração.'})});
    }
  });
};
