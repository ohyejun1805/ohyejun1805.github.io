const viewer = document.querySelector('.viewer')
if (viewer && viewer.showModal) {
  const [close, prev, next] = viewer.querySelectorAll('button')
  const image = new Image()
  viewer.querySelector('.slide').append(image)
  let group, index
  function display(position) {
    index = (position + group.length) % group.length
    const link = group[index]
    image.src = link.href
    image.alt = link.querySelector('img').alt
    viewer.querySelector('a').href = link.href
    const count = group.length > 1 ? (index + 1) + ' / ' + group.length + ', ' : ''
    viewer.querySelector('p').textContent = count + image.alt
  }
  for (const grid of document.querySelectorAll('.shots')) {
    const links = [...grid.querySelectorAll('a')]
    links.forEach((link, i) => link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      group = links
      prev.hidden = next.hidden = group.length === 1
      display(i)
      viewer.showModal()
    }))
  }
  close.onclick = () => viewer.close()
  prev.onclick = () => display(index - 1)
  next.onclick = () => display(index + 1)
  viewer.addEventListener('keydown', event => {
    if (group.length === 1) return
    if (event.key === 'ArrowLeft') prev.click()
    if (event.key === 'ArrowRight') next.click()
  })
}
