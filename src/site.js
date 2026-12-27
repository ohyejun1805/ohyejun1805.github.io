// 1) 위 단계로 돌아오면 방금 보던 항목을 표시한다
(function () {
  var KEY = 'oyj-here'
  function mark() {
    var prev = null
    try { prev = sessionStorage.getItem(KEY) } catch (e) {}
    var here = location.pathname
    document.querySelectorAll('a.row.was').forEach(function (a) { a.classList.remove('was') })
    if (prev && prev !== here) {
      var rows = document.querySelectorAll('a.row')
      for (var i = 0; i < rows.length; i++) {
        if (new URL(rows[i].href, location.href).pathname === prev) {
          rows[i].classList.add('was')
          var r = rows[i].getBoundingClientRect()
          if (r.top < 0 || r.bottom > innerHeight) rows[i].scrollIntoView({ block: 'center' })
          break
        }
      }
    }
    try { sessionStorage.setItem(KEY, here) } catch (e) {}
  }
  mark()
  addEventListener('pageshow', function (e) { if (e.persisted) mark() })
})()

// 2) 사진 크게 보기
;(function () {
  var viewer = document.querySelector('.viewer')
  if (!viewer || !viewer.showModal) return
  var img = viewer.querySelector('.v-slide img')
  var text = viewer.querySelector('.v-top p')
  var open = viewer.querySelector('.v-open')
  var prev = viewer.querySelector('.v-prev')
  var next = viewer.querySelector('.v-next')
  var group = [], index = 0
  function show(i) {
    index = (i + group.length) % group.length
    var link = group[index], thumb = link.querySelector('img')
    img.src = link.href
    img.alt = thumb ? thumb.alt : ''
    open.href = link.href
    text.textContent = (group.length > 1 ? (index + 1) + ' / ' + group.length + ', ' : '') + img.alt
  }
  document.querySelectorAll('[data-group]').forEach(function (box) {
    var links = Array.prototype.slice.call(box.querySelectorAll('a.zoom'))
    links.forEach(function (link, i) {
      link.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return
        e.preventDefault()
        group = links
        prev.hidden = next.hidden = links.length < 2
        show(i)
        viewer.showModal()
      })
    })
  })
  viewer.querySelector('.v-close').onclick = function () { viewer.close() }
  prev.onclick = function () { show(index - 1) }
  next.onclick = function () { show(index + 1) }
  viewer.addEventListener('click', function (e) { if (e.target === viewer) viewer.close() })
  viewer.addEventListener('keydown', function (e) {
    if (group.length < 2) return
    if (e.key === 'ArrowLeft') show(index - 1)
    if (e.key === 'ArrowRight') show(index + 1)
  })
})()

// 3) 긴 글의 차례에서 지금 읽는 절을 표시한다
;(function () {
  var toc = document.querySelector('.toc')
  if (!toc || !('IntersectionObserver' in window)) return
  var links = {}
  toc.querySelectorAll('a').forEach(function (a) { links[decodeURIComponent(a.hash.slice(1))] = a })
  var heads = document.querySelectorAll('.prose h2[id]')
  var current = null
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting && links[en.target.id]) {
        if (current) current.removeAttribute('aria-current')
        current = links[en.target.id]
        current.setAttribute('aria-current', 'true')
      }
    })
  }, { rootMargin: '0px 0px -70% 0px' })
  heads.forEach(function (h) { io.observe(h) })
})()
