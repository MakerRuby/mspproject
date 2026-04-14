const API = '/api';

async function loadProjects() {
  const res = await fetch(`${API}/projects`);
  const projects = await res.json();
  const list = document.getElementById('project-list');
  list.innerHTML = projects.map(p =>
    `<li data-id="${p.id}" onclick="selectProject(${p.id})">${p.name}</li>`
  ).join('');
}

async function selectProject(id) {
  document.querySelectorAll('#project-list li').forEach(el => {
    el.classList.toggle('active', parseInt(el.dataset.id) === id);
  });
  const res = await fetch(`${API}/literature?project_id=${id}`);
  const lits = await res.json();
  document.getElementById('content').innerHTML = `
    <h2 style="margin-bottom:16px">文献列表（${lits.length} 篇）</h2>
    ${lits.map(l => `<div style="padding:10px;border:1px solid #e2e8f0;border-radius:8px;margin-bottom:8px">
      <strong>${l.title}</strong><br>
      <span style="font-size:12px;color:#64748b">${l.authors} · ${l.journal} · ${l.year || ''}</span>
    </div>`).join('')}
  `;
}

document.getElementById('btn-new-project').addEventListener('click', async () => {
  const name = prompt('课题名称：');
  if (!name) return;
  await fetch(`${API}/projects`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ name, description: '' })
  });
  loadProjects();
});

loadProjects();
