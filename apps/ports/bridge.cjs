'use strict';
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { spawn } = require('node:child_process');
const readline = require('node:readline');

const windows = process.platform === 'win32';
const actions = new Set(['list', 'preview', 'import', 'rename', 'generate', 'open', 'ask']);
const failure = error => JSON.stringify({error});

class Engine {
  constructor(base) {
    this.base = base;
    this.selected = null;
    this.root = null;
    this.pdf = new Set();
    this.task = null;
  }

  canOpen(file) {
    return typeof file === 'string' && (file === this.root || this.pdf.has(file));
  }

  cancel() {
    const task = this.task;
    if (!task || !task.child.pid || task.cancelled) return;
    task.cancelled = true;
    if (windows) {
      const stop = spawn(path.join(process.env.SystemRoot, 'System32', 'taskkill.exe'),
        ['/PID', String(task.child.pid), '/T', '/F'], {windowsHide:true, stdio:'ignore'});
      stop.on('error', () => task.child.kill());
    } else {
      task.child.kill('SIGTERM');
    }
  }

  async run(request, progress) {
    if (this.task) return failure('Une opération est déjà en cours.');
    const args = JSON.parse(request);
    if (!actions.has(args.action)) return failure('Action inconnue.');
    if (['preview','import'].includes(args.action) &&
        (!this.selected || args.path !== this.selected)) {
      return failure('Sélectionne le fichier dans la fenêtre d’import.');
    }
    const exe = path.join(this.base, 'python', windows ? 'python.exe' : 'bin/python3');
    const llama = path.join(this.base, 'llama', windows ? 'llama-completion.exe' : 'llama-completion');
    const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'ai-psyche-'));
    const env = {...process.env, AI_PSYCHE_LLAMA:llama, TMP:temp, TEMP:temp, TMPDIR:temp};
    delete env.AI_PSYCHE_INSTRUCT_30B;
    delete env.AI_PSYCHE_EXPERT;
    // Le répertoire du moteur est le seul répertoire de travail du processus.
    const child = spawn(exe, ['-E','-s','-B','-u','-X','utf8','-m','reports.desktop'], {
      env, cwd:path.join(this.base, 'engine'), windowsHide:true, stdio:['pipe','pipe','ignore']
    });
    this.task = {child, cancelled:false};
    const unavailable = failure('Le moteur local ne répond pas. Vérifie que l’archive est entièrement extraite.');
    try {
      let result;
      let malformed = false;
      const closed = new Promise(resolve => {
        child.on('error', () => resolve(-1));
        child.on('close', resolve);
      });
      child.stdin.on('error', () => { malformed = true; });
      const lines = readline.createInterface({input:child.stdout, crlfDelay:Infinity});
      lines.on('line', line => {
        try {
          const event = JSON.parse(line);
          if (event.progress) progress(line);
          else if (result === undefined) result = event;
          else malformed = true;
        } catch { malformed = true; }
      });
      child.stdin.end(request,'utf8');
      const code = await closed;
      if (this.task.cancelled) return failure('Opération annulée.');
      if (code !== 0 || malformed || !result) return unavailable;
      if (result.result) {
        if (args.action === 'list') this.root = result.result.root;
        if (args.action === 'open') {
          this.pdf = new Set(['synthese.pdf','detail.pdf'].map(n=>path.join(result.result.pdf,n)));
        }
      }
      return JSON.stringify(result);
    } finally {
      this.task = null;
      fs.rmSync(temp,{recursive:true,force:true,maxRetries:3});
    }
  }
}
module.exports = {Engine};
