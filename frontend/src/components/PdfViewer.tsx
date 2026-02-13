import { useState } from 'react'
import { Document, Page, pdfjs } from 'react-pdf'
import { Button, Card, InputNumber, Space, Spin } from 'antd'

// 设置 PDF.js worker
pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.js`

interface PdfViewerProps {
  fileUrl: string
  className?: string
}

export default function PdfViewer({ fileUrl, className }: PdfViewerProps) {
  const [numPages, setNumPages] = useState<number>(0)
  const [pageNumber, setPageNumber] = useState<number>(1)
  const [loading, setLoading] = useState<boolean>(true)

  function onDocumentLoadSuccess({ numPages }: { numPages: number }): void {
    setNumPages(numPages)
    setLoading(false)
  }

  function changePage(offset: number): void {
    const newPage = pageNumber + offset
    if (newPage >= 1 && newPage <= numPages) {
      setPageNumber(newPage)
    }
  }

  function jumpToPage(page: number | null): void {
    if (page && page >= 1 && page <= numPages) {
      setPageNumber(page)
    }
  }

  return (
    <Card className={className}>
      <div style={{ marginBottom: 16 }}>
        <Space>
          <Button
            type="primary"
            disabled={pageNumber <= 1}
            onClick={() => changePage(-1)}
          >
            上一页
          </Button>
          <span>
            第{' '}
            <InputNumber
              min={1}
              max={numPages}
              value={pageNumber}
              onChange={jumpToPage}
              style={{ width: 60, margin: '0 8px' }}
            />{' '}
            页 / 共 {numPages} 页
          </span>
          <Button
            type="primary"
            disabled={pageNumber >= numPages}
            onClick={() => changePage(1)}
          >
            下一页
          </Button>
        </Space>
      </div>

      <div style={{ display: 'flex', justifyContent: 'center', minHeight: 600 }}>
        {loading && <Spin size="large" />}
        <Document
          file={fileUrl}
          onLoadSuccess={onDocumentLoadSuccess}
          loading={<Spin size="large" />}
          error={<div style={{ color: 'red' }}>加载 PDF 失败</div>}
        >
          <Page
            pageNumber={pageNumber}
            renderTextLayer={false}
            width={800}
          />
        </Document>
      </div>
    </Card>
  )
}