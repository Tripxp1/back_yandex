(() => {
  const root = document.getElementById('user-skills');
  if (!root) return;
  const input = document.getElementById('skill-input');
  const box = document.getElementById('skill-entry');
  const suggestions = document.getElementById('skill-suggestions');
  const csrf = () => document.cookie.split('; ').find(x => x.startsWith('csrftoken='))?.split('=')[1] || '';
  document.getElementById('show-skill-input')?.addEventListener('click', () => { box.classList.remove('d-none'); input.focus(); });
  let timer;
  input?.addEventListener('input', () => {
    clearTimeout(timer);
    const q = input.value.trim();
    if (!q) { suggestions.replaceChildren(); return; }
    timer = setTimeout(async () => {
      const response = await fetch(`${root.dataset.suggestUrl}?q=${encodeURIComponent(q)}`);
      const skills = await response.json();
      suggestions.replaceChildren();
      skills.forEach(skill => addChoice(skill.name, () => submitSkill({skill_id:skill.id})));
      if (!skills.some(s => s.name.toLowerCase() === q.toLowerCase())) {
        addChoice(`Создать «${q}»`, () => submitSkill({name:q}));
      }
    }, 250);
  });
  function addChoice(label, callback) {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'list-group-item list-group-item-action';
    button.textContent = label; button.addEventListener('click', callback); suggestions.append(button);
  }
  async function submitSkill(payload) {
    const response = await fetch(root.dataset.addUrl, {method:'POST', headers:{'X-CSRFToken':csrf(), 'Content-Type':'application/x-www-form-urlencoded'}, body:new URLSearchParams(payload)});
    const data = await response.json();
    if (!response.ok) { alert(data.error || 'Ошибка'); return; }
    if (data.added) {
      const tag = document.createElement('span');
      tag.className = 'badge text-bg-primary skill-tag'; tag.dataset.skillId = data.skill_id;
      tag.append(document.createTextNode(data.name + ' '));
      const remove = document.createElement('button'); remove.type='button'; remove.className='skill-remove'; remove.textContent='×'; remove.dataset.removeSkill='';
      tag.append(remove); root.append(tag);
    }
    input.value=''; suggestions.replaceChildren();
  }
  root.addEventListener('click', async (event) => {
    const button = event.target.closest('[data-remove-skill]');
    if (!button) return;
    const tag = button.closest('[data-skill-id]');
    const url = root.dataset.removeTemplate.replace('__SKILL_ID__', tag.dataset.skillId);
    const response = await fetch(url, {method:'POST', headers:{'X-CSRFToken':csrf()}});
    if (response.ok) tag.remove(); else alert('Не удалось удалить навык.');
  });
})();
