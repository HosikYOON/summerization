import { useState } from 'react'
import Navbar from '../components/Navbar'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface QAResult {
    question: string
    answer: string
    confidence_score: number | null
    model_name: string | null
    inference_time_ms: number | null
}

export default function QAPage() {
    const [context, setContext] = useState('')
    const [question, setQuestion] = useState('')
    const [result, setResult] = useState<QAResult | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()

        if (!context.trim() || context.length < 10) {
            setError('문맥 텍스트를 입력해주세요.')
            return
        }

        if (!question.trim() || question.length < 3) {
            setError('질문을 입력해주세요.')
            return
        }

        setLoading(true)
        setError(null)
        setResult(null)

        try {
            const response = await fetch(`${API_URL}/qa/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    context: context,
                    question: question,
                }),
            })

            if (!response.ok) {
                throw new Error('답변 생성에 실패했습니다.')
            }

            const data = await response.json()
            setResult(data)
        } catch (err) {
            setError(err instanceof Error ? err.message : '오류가 발생했습니다.')
        } finally {
            setLoading(false)
        }
    }

    const sampleContext = `삼성전자가 2026년 1분기 실적을 발표했다. 매출은 77조원으로 전년 동기 대비 15% 증가했으며, 영업이익은 12조원을 기록해 시장 예상치를 상회했다. 

특히 AI 반도체인 HBM(고대역폭메모리) 수요 급증이 실적 호조의 주요 원인으로 분석됐다. 삼성전자 관계자는 "AI 데이터센터 투자 확대로 HBM 수요가 크게 늘었다"며 "하반기에도 이런 추세가 이어질 것"이라고 전망했다.

한편, 스마트폰 사업 부문은 갤럭시 S26 시리즈 출시 효과로 점유율이 소폭 상승했다.`

    const sampleQuestions = [
        '삼성전자의 1분기 매출은 얼마인가?',
        '실적 호조의 주요 원인은 무엇인가?',
        '스마트폰 사업은 어떤 상황인가?',
    ]

    return (
        <>
            <Navbar />

            <main className="page">
                <div className="container">
                    <header className="page-header">
                        <h1 className="page-title">❓ AI 질의응답</h1>
                        <p className="page-description">
                            KoELECTRA 기반 MRC 모델로 뉴스 기사에 대한 질문에 답변합니다
                        </p>
                    </header>

                    <div className="card">
                        <form onSubmit={handleSubmit}>
                            <div className="form-group">
                                <label className="form-label">
                                    📄 문맥 (Context)
                                    <span style={{ color: 'var(--text-muted)', fontWeight: 400, marginLeft: '0.5rem' }}>
                                        뉴스 기사 본문
                                    </span>
                                </label>
                                <textarea
                                    className="form-textarea"
                                    value={context}
                                    onChange={(e) => setContext(e.target.value)}
                                    placeholder="질문에 대한 답변을 찾을 뉴스 기사 본문을 입력하세요..."
                                    style={{ minHeight: '180px' }}
                                />
                                <div style={{
                                    display: 'flex',
                                    justifyContent: 'flex-end',
                                    marginTop: '0.5rem'
                                }}>
                                    <button
                                        type="button"
                                        onClick={() => setContext(sampleContext)}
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

                            <div className="form-group">
                                <label className="form-label">
                                    ❓ 질문 (Question)
                                </label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={question}
                                    onChange={(e) => setQuestion(e.target.value)}
                                    placeholder="기사 내용에 대해 궁금한 점을 질문하세요..."
                                />

                                {context && (
                                    <div style={{
                                        display: 'flex',
                                        gap: '0.5rem',
                                        marginTop: '0.75rem',
                                        flexWrap: 'wrap'
                                    }}>
                                        {sampleQuestions.map((q, i) => (
                                            <button
                                                key={i}
                                                type="button"
                                                onClick={() => setQuestion(q)}
                                                style={{
                                                    background: 'var(--surface-light)',
                                                    border: '1px solid var(--border)',
                                                    borderRadius: '20px',
                                                    padding: '0.5rem 1rem',
                                                    color: 'var(--text-muted)',
                                                    fontSize: '0.875rem',
                                                    cursor: 'pointer',
                                                    transition: 'all 0.2s'
                                                }}
                                                onMouseEnter={(e) => {
                                                    e.currentTarget.style.borderColor = 'var(--primary)'
                                                    e.currentTarget.style.color = 'var(--text)'
                                                }}
                                                onMouseLeave={(e) => {
                                                    e.currentTarget.style.borderColor = 'var(--border)'
                                                    e.currentTarget.style.color = 'var(--text-muted)'
                                                }}
                                            >
                                                {q}
                                            </button>
                                        ))}
                                    </div>
                                )}
                            </div>

                            <button
                                type="submit"
                                className="btn btn-primary"
                                disabled={loading || !context.trim() || !question.trim()}
                                style={{ width: '100%' }}
                            >
                                {loading ? (
                                    <>
                                        <span className="spinner" style={{ width: 18, height: 18 }}></span>
                                        답변 생성 중...
                                    </>
                                ) : (
                                    <>🔍 답변 찾기</>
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
                                    💡 AI 답변
                                </div>
                                <p className="result-text" style={{ fontSize: '1.25rem', fontWeight: 500 }}>
                                    {result.answer}
                                </p>
                                <div className="result-meta">
                                    {result.confidence_score !== null && (
                                        <span>
                                            📊 신뢰도: {(result.confidence_score * 100).toFixed(1)}%
                                        </span>
                                    )}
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
