/**
 * 将 Axios blob 响应保存为本地文件。
 * 优先使用响应头 Content-Disposition 中的文件名，否则使用 fallbackName。
 */
function getHeader(headers, name) {
  if (!headers) return ''
  if (typeof headers.get === 'function') {
    const value = headers.get(name)
    if (value) return String(value)
  }
  return headers[name] || ''
}

export function saveBlobResponse(response, fallbackName = 'download.csv') {
  const blob = response.data instanceof Blob
    ? response.data
    : new Blob([response.data], { type: 'text/csv;charset=utf-8' })

  const disposition = getHeader(response.headers, 'content-disposition')
  let filename = fallbackName
  const match = /filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(disposition)
  if (match && match[1]) {
    try {
      filename = decodeURIComponent(match[1].replace(/"/g, ''))
    } catch (e) {
      filename = match[1].replace(/"/g, '')
    }
  }

  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
