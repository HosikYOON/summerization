import { useState, useEffect } from 'react'
import Navbar from '../components/Navbar'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Stats {
    total_articles: number
    total_summaries: number
    total_qa_pairs: number
    avg_inference_time_ms: number | null
    avg_rouge_l: number | null
}

interface HealthStatus {
    status: string
    database: string
    models: {
        summarization: boolean
        qa: boolean
        device: string
    }
}

export default function DashboardPage() {
    const [stats, setStats] = useState<Stats | null>(null)
    const [health, setHealth] = useState<HealthStatus | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        fetchData()
        const interval = setInterval(fetchData, 30000) // 30초마다 새로고침
        return () => clearInterval(interval)
    }, [])

    const fetchData = async () => {
        try {
            const [statsRes, healthRes] = await Promise.all([
                fetch(`${API_URL}/stats`),
                fetch(`${API_URL}/health`),
            ])

            if (statsRes.ok) {
                setStats(await statsRes.json())
            }
            if (healthRes.ok) {
                setHealth(await healthRes.json())
            }
            setError(null)
        } catch (err) {
            setError('서버에 연결할 수 없습니다.')
        } finally {
            setLoading(false)
        }
    }

    const getStatusColor = (status: string) => {
        if (status === 'ok') return 'var(--success)'
        if (status === 'degraded') return 'var(--accent)'
        return 'var(--error)'
    }

    return (
        <>
            <Navbar />

            <main className="page">
                <div className="container">
                    <header className="page-header">
                        <h1 className="page-title">📊 대시보드</h1>
                        <p className="page-description">
                            서비스 상태 및 통계 모니터링
                        </p>
                    </header>

                    {loading && (
                        <div className="loading">
                            <span className="spinner"></span>
                            데이터 로딩 중...
                        </div>
                    )}

                    {error && (
                        <div style={{
                            padding: '2rem',
                            background: 'rgba(239, 68, 68, 0.1)',
                            border: '1px solid var(--error)',
                            borderRadius: '16px',
                            textAlign: 'center',
                            color: 'var(--error)'
                        }}>
                            ⚠️ {error}
                        </div>
                    )}

                    {!loading && !error && (
                        <>
                            {/* Health Status */}
                            <div className="card" style={{ marginBottom: '2rem' }}>
                                <h2 style={{ marginBottom: '1.5rem', fontSize: '1.25rem' }}>
                                    🔧 시스템 상태
                                </h2>

                                <div className="grid-2">
                                    <div style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '1rem',
                                        padding: '1rem',
                                        background: 'var(--background)',
                                        borderRadius: '12px'
                                    }}>
                                        <div style={{
                                            width: 12,
                                            height: 12,
                                            borderRadius: '50%',
                                            background: health ? getStatusColor(health.status) : 'var(--text-muted)'
                                        }}></div>
                                        <div>
                                            <div style={{ fontWeight: 600 }}>API 서버</div>
                                            <div style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                                                {health?.status === 'ok' ? '정상 작동 중' : '상태 확인 필요'}
                                            </div>
                                        </div>
                                    </div>

                                    <div style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '1rem',
                                        padding: '1rem',
                                        background: 'var(--background)',
                                        borderRadius: '12px'
                                    }}>
                                        <div style={{
                                            width: 12,
                                            height: 12,
                                            borderRadius: '50%',
                                            background: health?.database === 'ok' ? 'var(--success)' : 'var(--error)'
                                        }}></div>
                                        <div>
                                            <div style={{ fontWeight: 600 }}>데이터베이스</div>
                                            <div style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                                                {health?.database === 'ok' ? '연결됨' : '연결 실패'}
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {health?.models && (
                                    <div style={{ marginTop: '1.5rem' }}>
                                        <h3 style={{ fontSize: '1rem', marginBottom: '1rem', color: 'var(--text-muted)' }}>
                                            ML 모델 상태
                                        </h3>
                                        <div className="grid-2">
                                            <div style={{
                                                padding: '1rem',
                                                background: 'var(--background)',
                                                borderRadius: '12px',
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                alignItems: 'center'
                                            }}>
                                                <span>📝 요약 모델 (KoBART)</span>
                                                <span style={{
                                                    padding: '0.25rem 0.75rem',
                                                    borderRadius: '20px',
                                                    fontSize: '0.75rem',
                                                    fontWeight: 600,
                                                    background: health.models.summarization
                                                        ? 'rgba(16, 185, 129, 0.2)'
                                                        : 'rgba(148, 163, 184, 0.2)',
                                                    color: health.models.summarization
                                                        ? 'var(--success)'
                                                        : 'var(--text-muted)'
                                                }}>
                                                    {health.models.summarization ? '로드됨' : '대기 중'}
                                                </span>
                                            </div>

                                            <div style={{
                                                padding: '1rem',
                                                background: 'var(--background)',
                                                borderRadius: '12px',
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                alignItems: 'center'
                                            }}>
                                                <span>❓ QA 모델 (BERT)</span>
                                                <span style={{
                                                    padding: '0.25rem 0.75rem',
                                                    borderRadius: '20px',
                                                    fontSize: '0.75rem',
                                                    fontWeight: 600,
                                                    background: health.models.qa
                                                        ? 'rgba(16, 185, 129, 0.2)'
                                                        : 'rgba(148, 163, 184, 0.2)',
                                                    color: health.models.qa
                                                        ? 'var(--success)'
                                                        : 'var(--text-muted)'
                                                }}>
                                                    {health.models.qa ? '로드됨' : '대기 중'}
                                                </span>
                                            </div>
                                        </div>

                                        <div style={{
                                            marginTop: '1rem',
                                            padding: '0.75rem 1rem',
                                            background: 'var(--background)',
                                            borderRadius: '8px',
                                            fontSize: '0.875rem',
                                            color: 'var(--text-muted)'
                                        }}>
                                            🖥️ 추론 장치: <strong style={{ color: 'var(--text)' }}>
                                                {health.models.device === 'cuda' ? 'GPU (CUDA)' : 'CPU'}
                                            </strong>
                                        </div>
                                    </div>
                                )}
                            </div>

                            {/* Statistics */}
                            <div className="card">
                                <h2 style={{ marginBottom: '1.5rem', fontSize: '1.25rem' }}>
                                    📈 서비스 통계
                                </h2>

                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-value">{stats?.total_articles || 0}</div>
                                        <div className="stat-label">총 기사 수</div>
                                    </div>

                                    <div className="stat-card">
                                        <div className="stat-value">{stats?.total_summaries || 0}</div>
                                        <div className="stat-label">생성된 요약</div>
                                    </div>

                                    <div className="stat-card">
                                        <div className="stat-value">{stats?.total_qa_pairs || 0}</div>
                                        <div className="stat-label">Q&A 쌍</div>
                                    </div>

                                    <div className="stat-card">
                                        <div className="stat-value">
                                            {stats?.avg_inference_time_ms
                                                ? `${stats.avg_inference_time_ms.toFixed(0)}ms`
                                                : '-'}
                                        </div>
                                        <div className="stat-label">평균 추론 시간</div>
                                    </div>
                                </div>

                                {stats?.avg_rouge_l && (
                                    <div style={{
                                        marginTop: '2rem',
                                        padding: '1.5rem',
                                        background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(14, 165, 233, 0.1))',
                                        borderRadius: '12px',
                                        border: '1px solid var(--primary)'
                                    }}>
                                        <div style={{
                                            display: 'flex',
                                            justifyContent: 'space-between',
                                            alignItems: 'center'
                                        }}>
                                            <div>
                                                <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>
                                                    📊 평균 ROUGE-L 스코어
                                                </div>
                                                <div style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
                                                    요약 품질 지표 (높을수록 좋음)
                                                </div>
                                            </div>
                                            <div style={{
                                                fontSize: '2rem',
                                                fontWeight: 700,
                                                color: 'var(--primary-light)'
                                            }}>
                                                {(stats.avg_rouge_l * 100).toFixed(1)}%
                                            </div>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </>
                    )}
                </div>
            </main>
        </>
    )
}
