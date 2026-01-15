-- 뉴스 기사 테이블
CREATE TABLE IF NOT EXISTS articles (
    id SERIAL PRIMARY KEY,
    url VARCHAR(512) UNIQUE NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    published_date TIMESTAMP,
    source VARCHAR(128),
    category VARCHAR(64),
    author VARCHAR(128),
    crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 요약 결과 테이블
CREATE TABLE IF NOT EXISTS summaries (
    id SERIAL PRIMARY KEY,
    article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
    summary_text TEXT NOT NULL,
    model_name VARCHAR(128),
    model_version VARCHAR(64),
    rouge_1 FLOAT,
    rouge_2 FLOAT,
    rouge_l FLOAT,
    inference_time_ms FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- QA 쌍 테이블
CREATE TABLE IF NOT EXISTS qa_pairs (
    id SERIAL PRIMARY KEY,
    article_id INTEGER REFERENCES articles(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    answer_start INTEGER,
    answer_end INTEGER,
    confidence_score FLOAT,
    model_name VARCHAR(128),
    model_version VARCHAR(64),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 사용자 피드백 테이블 (선택사항)
CREATE TABLE IF NOT EXISTS user_feedback (
    id SERIAL PRIMARY KEY,
    summary_id INTEGER REFERENCES summaries(id) ON DELETE SET NULL,
    qa_id INTEGER REFERENCES qa_pairs(id) ON DELETE SET NULL,
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스 생성
CREATE INDEX IF NOT EXISTS idx_articles_published_date ON articles(published_date DESC);
CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source);
CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category);
CREATE INDEX IF NOT EXISTS idx_articles_created_at ON articles(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_summaries_article_id ON summaries(article_id);
CREATE INDEX IF NOT EXISTS idx_summaries_created_at ON summaries(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_qa_article_id ON qa_pairs(article_id);
CREATE INDEX IF NOT EXISTS idx_qa_created_at ON qa_pairs(created_at DESC);

-- 업데이트 타임스탬프 자동 갱신 함수
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 트리거 설정
DROP TRIGGER IF EXISTS update_articles_updated_at ON articles;
CREATE TRIGGER update_articles_updated_at
    BEFORE UPDATE ON articles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 샘플 데이터 (개발용)
-- INSERT INTO articles (url, title, content, published_date, source, category)
-- VALUES 
--     ('https://example.com/news1', '제목 1', '내용 1...', NOW(), 'Example News', '정치'),
--     ('https://example.com/news2', '제목 2', '내용 2...', NOW(), 'Example News', '경제');
