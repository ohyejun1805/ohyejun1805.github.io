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
    viewer.querySelector('p').textContent = (index + 1) + ' / ' + group.length + ', ' + image.alt
  }
  for (const grid of document.querySelectorAll('.shots')) {
    const links = [...grid.querySelectorAll('a')]
    links.forEach((link, i) => link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      group = links
      display(i)
      viewer.showModal()
    }))
  }
  close.onclick = () => viewer.close()
  prev.onclick = () => display(index - 1)
  next.onclick = () => display(index + 1)
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') prev.click()
    if (event.key === 'ArrowRight') next.click()
  })
}
