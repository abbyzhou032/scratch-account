const form = document.getElementById('crawl-form');
const resultSection = document.getElementById('result');
const messageEl = document.getElementById('result-message');
const downloadBtn = document.getElementById('download-btn');

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const payload = {
    username: formData.get('username'),
    start_date: formData.get('start_date'),
    end_date: formData.get('end_date'),
    limit: Number(formData.get('limit')),
  };

  messageEl.textContent = '正在抓取并生成文档，请稍候...';
  resultSection.classList.remove('hidden');
  downloadBtn.style.display = 'none';

  try {
    const response = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || '请求失败');
    }

    messageEl.textContent = data.message;
    downloadBtn.href = data.download_url;
    downloadBtn.style.display = 'inline-block';
  } catch (error) {
    messageEl.textContent = `操作失败：${error.message}`;
    downloadBtn.style.display = 'none';
  }
});
