import { render, screen } from '@testing-library/react'
import PdfViewer from '../PdfViewer'

describe('PdfViewer', () => {
  it('应该渲染 PDF 查看器', () => {
    render(<PdfViewer fileUrl="test.pdf" />)
    // 由于 react-pdf 需要实际文件，这里只测试组件渲染
    expect(screen.getByRole('progressbar')).toBeInTheDocument()
  })
})