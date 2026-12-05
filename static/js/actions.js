function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  return parts.length === 2 ? parts.pop().split(';').shift() : '';
}
async function postAction(url) {
  const response = await fetch(url, {method:'POST', headers:{'X-CSRFToken':getCookie('csrftoken'), 'X-Requested-With':'XMLHttpRequest'}});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Не удалось выполнить действие');
  return data;
}
document.addEventListener('click', async (event) => {
  const complete = event.target.closest('[data-complete-project]');
  const participate = event.target.closest('[data-toggle-participate]');
  const button = complete || participate;
  if (!button) return;
  button.disabled = true;
  try {
    const data = await postAction(button.dataset.postUrl);
    if (complete) { button.remove(); document.querySelector('.badge')?.replaceChildren('Закрыт'); }
    if (participate) button.textContent = data.participating ? 'Отказаться от участия' : 'Участвовать';
  } catch (error) { alert(error.message); button.disabled = false; }
});
