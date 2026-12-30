// D.files contains only published, content-addressed resources. User data is never a URL.
const data = path => D.files[path][1];
const inFlight = new Set();

async function getBytes(path, controller) {
  const [, url, size] = D.files[path];
  const timer = setTimeout(() => controller.abort(), 45000);
  try {
    const result = await fetch(url, {
      mode: 'same-origin', credentials: 'omit', redirect: 'error', signal: controller.signal
    });
    if (!result.ok) throw Error(`HTTP ${result.status}`);
    const bytes = new Uint8Array(await result.arrayBuffer());
    if (bytes.length !== size) throw Error('Размер файла изменился');
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const hex = Array.from(digest, x => x.toString(16).padStart(2, '0')).join('');
    if (!url.startsWith(`files/${hex}.`)) throw Error('Контрольная сумма не совпала');
    return bytes;
  } finally {
    clearTimeout(timer);
  }
}

async function collect(entries, controller, progress) {
  const queue = [...entries].filter(([, value]) => typeof value === 'string');
  const total = queue.length;
  let done = 0;
  async function worker() {
    while (queue.length && !controller.signal.aborted) {
      const [key, path] = queue.shift();
      entries.set(key, await getBytes(path, controller));
      progress(++done, total);
    }
  }
  await Promise.all(Array.from({length: Math.min(total, 6)}, worker));
  // Replacing a Map value preserves order: the ZIP is independent of request order.
  return zipFiles(entries);
}

async function requestDownload(button) {
  const {pack, load} = button.dataset;
  const key = pack ? `zip:${pack}:${ctx.route?.id || ''}` : `file:${load}`;
  if (inFlight.has(key)) return;
  inFlight.add(key);
  const controller = new AbortController();
  const previous = [...button.childNodes];
  const progress = (done, total) => {
    if (button.isConnected) button.textContent = `Сборка ZIP · ${done} из ${total}`;
  };
  button.setAttribute('aria-busy', 'true');
  button.setAttribute('aria-disabled', 'true');
  button.textContent = pack ? 'Сборка ZIP…' : 'Загрузка…';
  try {
    if (pack) {
      const file = await collect(packEntries(pack), controller, progress);
      download(`NightPost-${pack}.zip`, file);
      notice(`Подготовлен ZIP: ${size(file.size)}. Распакуйте в пустую папку.`);
    } else {
      const bytes = await getBytes(load, controller);
      const name = (load.startsWith('tools/api/') ? 'API-' : '') + load.split('/').pop();
      download(name, new Blob([bytes], {type: D.files[load][0]}));
      notice(`Файл: ${name}`);
    }
  } catch (error) {
    controller.abort();
    notice('Не удалось получить файлы. Проверьте соединение и повторите загрузку или скачайте архив на главной странице.');
  } finally {
    inFlight.delete(key);
    button.replaceChildren(...previous);
    button.removeAttribute('aria-busy');
    button.removeAttribute('aria-disabled');
  }
}
