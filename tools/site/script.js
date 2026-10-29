const q = document.getElementById('q');
const groups = [...document.querySelectorAll('.index details')];
const links = [...document.querySelectorAll('.index a')];
const status = document.getElementById('filter-status');
let filtering = false;

q.addEventListener('input', () => {
  const value = q.value.trim().toLowerCase();
  if (value && !filtering) groups.forEach(group => group.dataset.wasOpen = String(group.open));
  links.forEach(link => link.hidden = !link.textContent.toLowerCase().includes(value));
  groups.forEach(group => {
    const hit = [...group.querySelectorAll('a')].some(link => !link.hidden);
    group.hidden = !hit;
    if (value) group.open = hit;
    else if (filtering) group.open = group.dataset.wasOpen === 'true';
  });
  const count = links.filter(link => !link.hidden).length;
  status.textContent = count ? `${count} node${count === 1 ? '' : 's'}${value ? ' found' : ''}` : 'No matching nodes';
  filtering = Boolean(value);
});

function openCurrent() {
  let hash;
  try { hash = decodeURIComponent(location.hash); }
  catch { hash = location.hash; }
  const current = links.find(link => link.getAttribute('href') === hash);
  links.forEach(link => {
    if (link === current) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  const group = current && current.closest('details');
  if (group) group.open = true;
}
window.addEventListener('hashchange', openCurrent);
openCurrent();
