"""大模型接口。默认 Anthropic Claude；也支持 OpenAI 兼容接口、本地 Ollama，以及测试用的 mock。

每个评分者 = (provider, model)。同一份材料交给多个评分者各自独立打分，最后取多数票或平均。
"""
import json, os, re, time, base64, random, urllib.request, subprocess, tempfile, shutil

def _post(url, headers, body, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def _json_from(text):
    """从模型回复里取出第一个 JSON 对象。"""
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        raise ValueError('回复里没有 JSON')
    return json.loads(m.group(0))

class Rater:
    def __init__(self, provider, model, name=None):
        self.effort = None
        if '@' in model:                      # e.g. codex:default@medium -> a second rater at a different effort
            model, self.effort = model.split('@', 1)
        self.provider, self.model = provider, model
        self.name = name or f'{provider}:{model}' + (f'@{self.effort}' if self.effort else '')

    def ask(self, prompt, images=None, retries=3):
        """发一个提示，返回解析好的 JSON。images: [(mime, bytes)]"""
        for k in range(retries):
            try:
                return _json_from(self._call(prompt, images or []))
            except Exception as e:  # 网络或格式错误：退避重试
                if k == retries - 1:
                    raise
                time.sleep(2 ** k)

    def _call(self, prompt, images):
        p = self.provider
        if p == 'anthropic':
            content = [{'type': 'image', 'source': {'type': 'base64', 'media_type': m, 'data': base64.b64encode(b).decode()}} for m, b in images]
            content.append({'type': 'text', 'text': prompt})
            r = _post('https://api.anthropic.com/v1/messages',
                      {'x-api-key': os.environ['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01', 'content-type': 'application/json'},
                      {'model': self.model, 'max_tokens': 8000, 'messages': [{'role': 'user', 'content': content}]})
            return ''.join(c.get('text', '') for c in r['content'])
        if p == 'openai':
            content = [{'type': 'text', 'text': prompt}] + [{'type': 'image_url', 'image_url': {'url': f'data:{m};base64,' + base64.b64encode(b).decode()}} for m, b in images]
            base = os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1')
            r = _post(base + '/chat/completions', {'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'content-type': 'application/json'},
                      {'model': self.model, 'messages': [{'role': 'user', 'content': content}]})
            return r['choices'][0]['message']['content']
        if p == 'ollama':
            r = _post(os.environ.get('OLLAMA_URL', 'http://localhost:11434') + '/api/generate', {'content-type': 'application/json'},
                      {'model': self.model, 'prompt': prompt, 'stream': False, 'format': 'json',
                       'images': [base64.b64encode(b).decode() for _, b in images]})
            return r['response']
        if p == 'codex':
            return self._codex(prompt, images)
        if p == 'mock':
            return self._mock(prompt)
        raise ValueError('unknown provider: ' + p)

    def _codex(self, prompt, images):
        """Use the Codex CLI signed in with a ChatGPT plan (Plus, Pro, ...), so no API key is needed.
        Model: 'codex:default' uses Codex's default model; 'codex:<model>' picks one.
        Reasoning effort comes from KMAP_CODEX_EFFORT (default: high). Usage counts toward your plan's Codex limits."""
        exe = shutil.which('codex')
        if not exe:
            raise RuntimeError('Codex CLI not found. Install it with: npm i -g @openai/codex, then run `codex` once to sign in.')
        work = tempfile.mkdtemp(prefix='kmap_codex_')
        out = os.path.join(work, 'answer.txt')
        cmd = [exe, 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '-C', work, '-o', out,
]
        eff = self.effort or os.environ.get('KMAP_CODEX_EFFORT', 'high')   # set KMAP_CODEX_EFFORT= (empty) to leave Codex's own setting
        if eff:
            cmd += ['-c', 'model_reasoning_effort="%s"' % eff]
        if self.model and self.model != 'default':
            cmd += ['-m', self.model]
        for k, (m, b) in enumerate(images):
            ip = os.path.join(work, f'img{k}' + ('.png' if 'png' in m else '.jpg'))
            open(ip, 'wb').write(b)
            cmd += ['-i', ip]
        cmd.append('-')                     # read the prompt from stdin (long prompts do not fit on a command line)
        task = ('You are only a rater. Do not run any commands or edit any files. '
                'Read the task below and reply with the JSON it asks for, nothing else.\n\n' + prompt)
        r = subprocess.run(cmd, input=task, text=True, encoding='utf-8', capture_output=True, timeout=1800)
        try:
            if os.path.exists(out) and open(out, encoding='utf-8').read().strip():
                return open(out, encoding='utf-8').read()
            if r.returncode != 0:
                raise RuntimeError('codex exec failed: ' + (r.stderr or r.stdout)[-500:])
            return r.stdout
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def _mock(self, prompt):
        """测试用：按固定随机种子给出格式正确的假结果，不代表任何真实评分。"""
        ids = re.findall(r'^==(\S+)', prompt, re.M)
        rnd = random.Random(self.name + str(len(prompt)))
        skills = re.findall(r'^- (.+)$', prompt.split('SKILLS:')[-1], re.M)[:30] if 'SKILLS:' in prompt else []
        out = {}
        for i in ids:
            if 'TASK=map' in prompt:
                out[i] = {'skills': rnd.sample(skills, k=min(2, len(skills)))}
            elif 'TASK=art' in prompt:
                out[i] = {'score': rnd.choice([3, 3.5, 4, 4.5]), 'status': 'finished'}
            else:
                out[i] = {'reg': rnd.choice(['deliberate', 'deliberate', 'casual', 'venting']), 'fragment': False, 'own': True,
                          'type': rnd.choice(['arg', 'read', 'create', 'ask', 'self', 'do']), 'score': rnd.choice([1.5, 2, 2.5, 3]), 'done': rnd.choice([0, 0, 1, 2])}
        return json.dumps(out)

def raters_from(spec):
    """'anthropic:claude-opus-4-5,anthropic:claude-sonnet-4-5' -> [Rater]"""
    out = []
    for s in spec.split(','):
        p, m = s.strip().split(':', 1)
        out.append(Rater(p, m))
    return out
