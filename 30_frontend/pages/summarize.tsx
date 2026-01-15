import { useState } from 'react'
import Navbar from '../components/Navbar'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface SummaryResult {
    summary_text: string
    model_name: string | null
    inference_time_ms: number | null
}

export default function SummarizePage() {
    const [text, setText] = useState('')
    const [result, setResult] = useState<SummaryResult | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()

        if (!text.trim() || text.length < 100) {
            setError('최소 100자 이상의 텍스트를 입력해주세요.')
            return
        }

        setLoading(true)
        setError(null)
        setResult(null)

        try {
            const response = await fetch(`${API_URL}/summarize/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    max_length: 128,
                    num_beams: 4,
                }),
            })

            if (!response.ok) {
                throw new Error('요약 생성에 실패했습니다.')
            }

            const data = await response.json()
            setResult(data)
        } catch (err) {
            setError(err instanceof Error ? err.message : '오류가 발생했습니다.')
        } finally {
            setLoading(false)
        }
    }

    const sampleText = `정부는 오늘 2026년 경제성장률 전망치를 기존 2.8%에서 3.0%로 상향 조정했다고 밝혔다. 기획재정부는 이번 상향 조정의 주요 요인으로 반도체 중심의 수출 호조와 내수 경기 회복을 꼽았다. 

특히 AI 반도체 수요 급증으로 인한 수출 증가세가 예상보다 강하게 나타나고 있으며, 소비심리 개선과 함께 민간소비도 회복세를 보이고 있다고 설명했다.

다만 글로벌 경제 불확실성과 지정학적 리스크는 여전히 경계해야 할 요인으로 지목됐다. 정부 관계자는 "대내외 리스크 요인에 대한 모니터링을 강화하고, 필요시 적극적인 정책 대응을 해나가겠다"고 밝혔다.`

    return (
        <>
            <Navbar />

            <main className="page">
                <div className="container">
                    <header className="page-header">
                        <h1 className="page-title">📝 AI 뉴스 요약</h1>
                        <p className="page-description">
                            KoBART 기반 딥러닝 모델로 뉴스 기사를 자동 요약합니다
                        </p>
                    </header>

                    <div className="card">
                        <form onSubmit={handleSubmit}>
                            <div className="form-group">
                                <label className="form-label">
                                    뉴스 본문 입력
                                    <span style={{ color: 'var(--text-muted)', fontWeight: 400, marginLeft: '0.5rem' }}>
                                        (최소 100자)
                                    </span>
                                </label>
                                <textarea
                                    className="form-textarea"
                                    value={text}
                                    onChange={(e) => setText(e.target.value)}
                                    placeholder="요약할 뉴스 기사 본문을 입력하세요..."
                                    style={{ minHeight: '250px' }}
                                />
                                <div style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    marginTop: '0.5rem',
                                    color: 'var(--text-muted)',
                                    fontSize: '0.875rem'
                                }}>
                                    <span>{text.length}자</span>
                                    <button
                                        type="button"
                                        onClick={() => setText(sampleText)}
                                        style={{
                                            background: 'none',
                                            border: 'none',
                                            color: 'var(--primary-light)',
                                            cursor: 'pointer',
                                            fontSize: '0.875rem'
                                        }}
                                    >
                                        예시 텍스트 사용
                                    </button>
                                </div>
                            </div>

                            <button
                                type="submit"
                                className="btn btn-primary"
                                disabled={loading || !text.trim()}
                                style={{ width: '100%' }}
                            >
                                {loading ? (
                                    <>
                                        <span className="spinner" style={{ width: 18, height: 18 }}></span>
                                        요약 생성 중...
                                    </>
                                ) : (
                                    <>✨ 요약 생성</>
                                )}
                            </button>
                        </form>

                        {error && (
                            <div style={{
                                marginTop: '1.5rem',
                                padding: '1rem',
                                background: 'rgba(239, 68, 68, 0.1)',
                                border: '1px solid var(--error)',
                                borderRadius: '12px',
                                color: 'var(--error)'
                            }}>
                                ⚠️ {error}
                            </div>
                        )}

                        {result && (
                            <div className="result-box">
                                <div className="result-label">
                                    ✨ AI 요약 결과
                                </div>
                                <p className="result-text">{result.summary_text}</p>
                                <div className="result-meta">
                                    {result.model_name && (
                                        <span>🤖 모델: {result.model_name.split('/').pop()}</span>
                                    )}
                                    {result.inference_time_ms && (
                                        <span>⏱️ 처리 시간: {result.inference_time_ms.toFixed(0)}ms</span>
                                    )}
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </main>
        </>
    )
}
