import {check} from './core.mjs'
const $ = selector => document.querySelector(selector)
const menu = $('#menu')
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open))
  menu.setAttribute('aria-label', open ? '关闭导航' : '打开导航')
  $('#nav').classList.toggle('open', open)
}
menu.onclick = () => toggleMenu(menu.getAttribute('aria-expanded') !== 'true')
$('#nav').onclick = () => toggleMenu(false)
const dialog = $('dialog')
const query = $('#query')
const results = [...dialog.querySelectorAll('a')]
function search() {
  const keywords = query.value.toLowerCase().trim().split(/\s+/)
  for (const link of results) link.hidden = !keywords.every(word => link.textContent.toLowerCase().includes(word))
  $('#empty').hidden = results.some(item => !item.hidden)
}
function showSearch() {
  toggleMenu(false)
  query.value = ''
  search()
  dialog.showModal()
  query.focus()
}
$('#open-search').onclick = showSearch
$('#cancel').onclick = () => dialog.close()
dialog.addEventListener('click', e => {
  if (e.target === dialog || e.target.closest('a')) dialog.close()
})
query.oninput = search
query.onkeydown = e => {
  if (e.key === 'Enter' && !e.isComposing) results.find(item => !item.hidden)?.click()
}
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !e.isComposing) { toggleMenu(false); if (dialog.open) dialog.close() }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    showSearch()
  }
})
const filters = document.querySelectorAll('[data-cat]')
for (const button of filters) button.onclick = () => {
  for (const option of filters) option.setAttribute('aria-pressed', String(option === button))
  for (const row of document.querySelectorAll('[data-kind]')) {
    row.hidden = button.dataset.cat !== 'all' && row.dataset.kind !== button.dataset.cat
  }
}
if ($('#experiment')) {
  const read = name => $(`input[name="${name}"]:checked`).value
  const report = $('#report')
  const update = () => {
    report.replaceChildren()
    $('#logic').textContent = 'result ≥ x ∧ result ≥ y' + (read('spec') === 'exact' ? ' ∧ (result = x ∨ result = y)' : '')
  }
  $('#experiment').onchange = update
  update()
  $('#run').onclick = () => {
    const impl = read('impl')
    const {failed,first} = check(impl, read('spec'))
    const title = document.createElement('strong')
    title.textContent = `${(65536-failed).toLocaleString('en-US')} / 65,536 组通过`
    const note = document.createElement('p')
    if (first) {
      const [x,y,result] = first
      note.textContent = `${failed.toLocaleString('en-US')} 组未通过。第一个反例是 (${x}, ${y})，函数返回 ${result}，实际较大值为 ${Math.max(x,y)}。`
    } else {
      note.textContent = impl === 'cap' ? '虽然全部通过，但 max(2, 7) 也会返回 255。试试第二条契约。' : '所有输入都满足所选契约。换一个实现，看看这条契约能排除哪些错误。'
    }
    report.replaceChildren(title,note)
  }
}
