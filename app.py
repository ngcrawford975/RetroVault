import os
import hmac
import re
from pathlib import Path
from functools import wraps
from flask import Flask, request, render_template, redirect, url_for, session, abort, send_from_directory, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', '')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_UPLOAD_MB', '512')) * 1024 * 1024
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
ROM_ROOT = Path('/roms')
SYSTEMS = {
 'nes': ('NES', {'.nes','.zip'}), 'snes': ('SNES', {'.sfc','.smc','.zip'}),
 'gb': ('Game Boy', {'.gb','.zip'}), 'gbc': ('Game Boy Color', {'.gbc','.zip'}),
 'gba': ('Game Boy Advance', {'.gba','.zip'}),
 'segaMD': ('Sega Genesis', {'.md','.gen','.bin','.zip'}),
 'n64': ('Nintendo 64', {'.n64','.z64','.v64','.zip'}),
 'psx': ('PlayStation', {'.cue','.bin','.chd','.pbp','.zip'}),
 'arcade': ('Arcade (FBNeo)', {'.zip'}),
}
# Keep file names plain and ensure nothing escapes the ROM root.
def valid_name(name):
 return name == secure_filename(name) and name not in ('', '.', '..') and len(name) <= 180

def login_required(fn):
 @wraps(fn)
 def wrapper(*args, **kwargs):
  if not session.get('ok'): return redirect(url_for('login'))
  return fn(*args, **kwargs)
 return wrapper

@app.after_request
def headers(resp):
 resp.headers['X-Content-Type-Options'] = 'nosniff'
 resp.headers['X-Frame-Options'] = 'SAMEORIGIN'
 resp.headers['Referrer-Policy'] = 'no-referrer'
 resp.headers['Cache-Control'] = 'no-store' if request.path != '/rom/' else 'private, max-age=3600'
 return resp

@app.get('/login')
def login(): return render_template('login.html')

@app.post('/login')
def do_login():
 password = os.getenv('RETROVAULT_PASSWORD', '')
 if not password or not hmac.compare_digest(request.form.get('password',''), password):
  flash('Incorrect password'); return redirect(url_for('login'))
 session.clear(); session['ok'] = True
 return redirect(url_for('index'))

@app.post('/logout')
@login_required
def logout():
 session.clear(); return redirect(url_for('login'))

@app.get('/')
@login_required
def index():
 games=[]
 for core, (label, exts) in SYSTEMS.items():
  folder=ROM_ROOT/core
  if folder.exists():
   for p in sorted(folder.iterdir()):
    if p.is_file() and not p.is_symlink() and p.suffix.lower() in exts:
     games.append({'core':core,'system':label,'name':p.name,'title':p.stem.replace('_',' ').replace('-',' ')})
 return render_template('index.html',games=games,systems=SYSTEMS)

@app.post('/upload')
@login_required
def upload():
 core=request.form.get('core','')
 if core not in SYSTEMS: abort(400)
 f=request.files.get('file')
 if not f or not valid_name(f.filename) or Path(f.filename).suffix.lower() not in SYSTEMS[core][1]:
  flash('Invalid filename or unsupported file extension'); return redirect(url_for('index'))
 folder=ROM_ROOT/core; folder.mkdir(parents=True,exist_ok=True)
 dest=folder/f.filename
 if dest.exists(): flash('File already exists; rename it before uploading')
 else:
  f.save(dest); flash('Uploaded '+f.filename)
 return redirect(url_for('index'))

@app.post('/delete/<core>/<name>')
@login_required
def delete(core,name):
 if core not in SYSTEMS or not valid_name(name): abort(404)
 p=ROM_ROOT/core/name
 if not p.is_file() or p.is_symlink(): abort(404)
 p.unlink(); flash('Deleted '+name)
 return redirect(url_for('index'))

@app.get('/rom/<core>/<name>')
@login_required
def rom(core,name):
 if core not in SYSTEMS or not valid_name(name) or Path(name).suffix.lower() not in SYSTEMS[core][1]: abort(404)
 return send_from_directory(ROM_ROOT/core,name,as_attachment=False)

@app.get('/play/<core>/<name>')
@login_required
def play(core,name):
 if core not in SYSTEMS or not valid_name(name): abort(404)
 p=ROM_ROOT/core/name
 if not p.is_file() or p.is_symlink() or p.suffix.lower() not in SYSTEMS[core][1]: abort(404)
 return render_template('play.html',core=core,name=name,game_url=url_for('rom',core=core,name=name),title=p.stem)

@app.errorhandler(413)
def too_large(e): return 'File too large; raise MAX_UPLOAD_MB in compose.yaml if needed.',413

if __name__=='__main__': app.run(host='0.0.0.0',port=8080)
