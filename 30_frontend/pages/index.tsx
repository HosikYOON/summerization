import Link from 'next/link'
import Navbar from '../components/Navbar'

export default function Home() {
    const features = [
        {
            icon: '📝',
            title: 'AI 뉴스 요약',
            description: 'KoBART 기반 딥러닝 모델로 긴 뉴스 기사를 핵심만 담은 요약문으로 자동 변환합니다.',
        },
        {
            icon: '❓',
            title: '질의응답 (Q&A)',
            description: 'KoELECTRA 기반 MRC 모델로 뉴스 기사 내용에 대한 질문에 정확하게 답변합니다.',
        },
        {
            icon: '📊',
            title: '실시간 분석',
            description: 'ROUGE 스코어, 추론 시간 등 AI 모델의 성능을 실시간으로 모니터링합니다.',
        },
    ]

    return (
        <>
            <Navbar />

            {/* Hero Section */}
            <section className="hero">
                <div className="container">
                    <div className="hero-content">
                        <div>
                            <h1 className="hero-title">
                                AI로 뉴스를<br />
                                <span className="gradient-text">스마트하게 요약</span>
                            </h1>
                            <p className="hero-description">
                                KoBART와 KoELECTRA 기반의 최신 NLP 기술로 뉴스 기사를 자동 요약하고,
                                궁금한 내용에 대해 질문하세요.
                            </p>
                            <div className="hero-buttons">
                                <Link href="/summarize" className="btn btn-primary">
                                    🚀 요약 시작하기
                                </Link>
                                <Link href="/qa" className="btn btn-secondary">
                                    ❓ Q&A 해보기
                                </Link>
                            </div>
                        </div>

                        <div style={{
                            background: 'var(--surface)',
                            borderRadius: '20px',
                            padding: '2rem',
                            border: '1px solid var(--border)'
                        }}>
                            <div style={{
                                background: 'var(--background)',
                                borderRadius: '12px',
                                padding: '1.5rem',
                                marginBottom: '1rem'
                            }}>
                                <div style={{ color: 'var(--text-muted)', fontSize: '0.875rem', marginBottom: '0.5rem' }}>
                                    📄 원본 뉴스
                                </div>
                                <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
                                    정부가 2026년 경제성장률 전망치를 상향 조정하며 하반기 경기 회복에 대한
                                    기대감을 높였다. 수출 호조와 내수 회복이 주요 요인으로 분석된다.
                                    다만 글로벌 경제 불확실성은 여전히 리스크 요인으로...
                                </p>
                            </div>

                            <div style={{
                                display: 'flex',
                                justifyContent: 'center',
                                padding: '0.5rem 0'
                            }}>
                                <span style={{ fontSize: '1.5rem' }}>⬇️</span>
                            </div>

                            <div style={{
                                background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(14, 165, 233, 0.2))',
                                borderRadius: '12px',
                                padding: '1.5rem',
                                border: '1px solid var(--primary)'
                            }}>
                                <div style={{ color: 'var(--primary-light)', fontSize: '0.875rem', marginBottom: '0.5rem' }}>
                                    ✨ AI 요약
                                </div>
                                <p style={{ fontWeight: '500' }}>
                                    정부가 2026년 경제성장률 전망을 상향 조정, 수출 호조와 내수 회복이 주요 원인.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="features">
                <div className="container">
                    <h2 className="section-title">주요 기능</h2>
                    <p className="section-subtitle">
                        최신 NLP 기술로 뉴스를 더 스마트하게 소비하세요
                    </p>

                    <div className="features-grid">
                        {features.map((feature, index) => (
                            <div key={index} className="feature-card">
                                <div className="feature-icon">{feature.icon}</div>
                                <h3 className="feature-title">{feature.title}</h3>
                                <p className="feature-description">{feature.description}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer className="footer">
                <div className="container footer-content">
                    <p className="footer-text">
                        © 2026 AI 뉴스 요약 플랫폼. KoBART/KoELECTRA 기반 NLP 서비스.
                    </p>
                    <p className="footer-text">
                        Powered by FastAPI + Next.js
                    </p>
                </div>
            </footer>
        </>
    )
}
