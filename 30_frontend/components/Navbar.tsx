import Link from 'next/link'
import { useRouter } from 'next/router'

export default function Navbar() {
    const router = useRouter()

    const navItems = [
        { href: '/', label: '홈' },
        { href: '/summarize', label: '요약' },
        { href: '/qa', label: 'Q&A' },
        { href: '/dashboard', label: '대시보드' },
    ]

    return (
        <nav className="navbar">
            <div className="container navbar-content">
                <Link href="/" className="logo">
                    <div className="logo-icon">📰</div>
                    <span>AI 뉴스 요약</span>
                </Link>

                <div className="nav-links">
                    {navItems.map(item => (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`nav-link ${router.pathname === item.href ? 'active' : ''}`}
                        >
                            {item.label}
                        </Link>
                    ))}
                </div>
            </div>
        </nav>
    )
}
