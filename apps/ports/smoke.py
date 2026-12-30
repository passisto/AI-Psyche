"""Recette locale de la coque commune sur Mac, profil éphémère synthétique."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from package import CACHE, ROOT, common, copy

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    common(base)
    home = base / "profil"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
    app = base / "app"
    exe = CACHE / "mac-test/Electron.app/Contents/MacOS/Electron"
    (base / "python/bin").mkdir(parents=True)
    (base / "python/bin/python3").symlink_to(sys.executable)
    copy(
        ROOT / "target/release/psyche-importer",
        base / "engine/target/release/psyche-importer",
    )
    # Vérifier le pont réellement empaqueté avec un chemin contenant des accents.
    sys.path.insert(0, str(ROOT / "tests"))
    from consultation_samples import archive

    src = home / "Essai illustré.json"
    src.write_text(json.dumps(archive("atelier")))
    script = """
const {Engine} = require('./bridge.cjs');
const assert = require('node:assert/strict');
const path = require('node:path');
const engine = new Engine(path.dirname(process.cwd()));
async function run(action,fields={}) {
  const result=JSON.parse(await engine.run(JSON.stringify({action,...fields}),()=>{}));
  if (result.error) throw Error(result.error);
  return result.result;
}
(async()=>{
  const file=path.join(process.env.HOME,'Essai illustré.json');
  assert.equal(engine.canOpen(file), false);
  await assert.rejects(run('preview',{path:file}));
  engine.selected=file;
  const preview=await run('preview',{path:file});
  const dossier=await run('import',{path:file,name:'Atelier privé',archive:preview.archive});
  const result=await run('list');
  assert(result.root.startsWith(process.env.HOME));
  assert.equal(result.people[dossier.id].name,'Atelier privé');
  assert(engine.canOpen(result.root));
  console.log('Import natif par le pont réussi');
})();
"""
    subprocess.run(["node", "-e", script], env=env, cwd=app, check=True)
    # Tester l’interface compilée et sa première requête, puis quitter automatiquement.
    main = app / "main.cjs"
    src = main.read_text().replace(
        "const local = session.",
        """app.on('web-contents-created', (_,contents)=>{
        contents.on('console-message', (info)=>console.log('renderer', info.message));
    });
    const local = session.""",
    )
    src = src.replace(
        "return engine.run(request", "const response = await engine.run(request"
    )
    src = src.replace("ipcMain.handle('run', (", "ipcMain.handle('run', async (")
    src = src.replace(
        "    });\n  });\n  ipcMain.on('cancel'",
        """    });
    const data = JSON.parse(response).result;
    if(data && data.people && Object.keys(data.people).length===1) {
      console.log('Interface connectée au dossier synthétique');
      setTimeout(()=>app.quit(),2500);
    }
    return response;
  });
  ipcMain.on('cancel'""",
    )
    main.write_text(src)
    process = subprocess.run(
        [exe, "--user-data-dir=" + str(home / "electron"), app],
        env=env,
        timeout=32,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    print(process.stdout)
    assert "Interface connectée au dossier synthétique" in process.stdout
