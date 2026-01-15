# -*- coding: utf-8 -*-
"""
뉴스 기사 수집을 위한 Scrapy Spider

사용법:
    scrapy crawl news -a source=example
"""
import scrapy
from datetime import datetime
from scrapy_crawler.items import NewsArticle


class NewsSpider(scrapy.Spider):
    name = 'news'
    
    # 크롤링 대상 도메인 (robots.txt 준수)
    allowed_domains = []
    start_urls = []
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
    }
    
    def __init__(self, source=None, *args, **kwargs):
        super(NewsSpider, self).__init__(*args, **kwargs)
        
        # 소스별 시작 URL 설정
        # 실제 배포시에는 허가된 뉴스 사이트 또는 공개 API 사용
        self.source = source
        
        if source == 'example':
            # 예제: RSS 피드 또는 공개 뉴스 API 사용 권장
            self.start_urls = [
                'https://news.google.com/rss?hl=ko&gl=KR&ceid=KR:ko',
            ]
            self.allowed_domains = ['news.google.com']
        
    def parse(self, response):
        """
        메인 파싱 함수
        
        실제 사이트 구조에 맞게 CSS/XPath 선택자 수정 필요
        """
        self.logger.info(f'Parsing: {response.url}')
        
        # RSS 피드 예제
        if 'rss' in response.url or 'atom' in response.url:
            yield from self.parse_rss(response)
        else:
            # HTML 페이지 파싱
            yield from self.parse_html(response)
    
    def parse_rss(self, response):
        """RSS/Atom 피드 파싱"""
        # XML 네임스페이스 처리
        response.selector.remove_namespaces()
        
        for item in response.xpath('//item'):
            article_url = item.xpath('./link/text()').get()
            
            if article_url:
                # 각 기사 페이지로 이동
                yield scrapy.Request(
                    url=article_url,
                    callback=self.parse_article,
                    meta={'source': self.source}
                )
    
    def parse_html(self, response):
        """HTML 페이지에서 기사 링크 추출"""
        # 예제: 기사 링크 선택자 (실제 사이트에 맞게 수정)
        article_links = response.css('a.article-link::attr(href)').getall()
        
        for link in article_links:
            article_url = response.urljoin(link)
            yield scrapy.Request(
                url=article_url,
                callback=self.parse_article,
                meta={'source': self.source}
            )
    
    def parse_article(self, response):
        """개별 기사 페이지 파싱"""
        # 실제 사이트 구조에 맞게 선택자 수정 필요
        # 아래는 일반적인 예제
        
        article = NewsArticle()
        
        article['url'] = response.url
        article['source'] = response.meta.get('source', self.source)
        article['crawled_at'] = datetime.now()
        
        # 제목 추출
        article['title'] = self.extract_title(response)
        
        # 본문 추출
        article['content'] = self.extract_content(response)
        
        # 발행일 추출
        article['published_date'] = self.extract_date(response)
        
        # 카테고리 추출
        article['category'] = self.extract_category(response)
        
        # 작성자 추출
        article['author'] = self.extract_author(response)
        
        # 필수 필드 검증
        if article['title'] and article['content']:
            yield article
        else:
            self.logger.warning(f'Incomplete article data: {response.url}')
    
    def extract_title(self, response):
        """기사 제목 추출"""
        # 여러 선택자 시도
        title = (
            response.css('h1.article-title::text').get() or
            response.css('h1::text').get() or
            response.xpath('//meta[@property="og:title"]/@content').get() or
            response.css('title::text').get()
        )
        return title.strip() if title else None
    
    def extract_content(self, response):
        """기사 본문 추출"""
        # 본문 단락들을 추출하여 결합
        paragraphs = (
            response.css('article p::text').getall() or
            response.css('.article-content p::text').getall() or
            response.css('.content p::text').getall()
        )
        
        if paragraphs:
            content = '\n\n'.join([p.strip() for p in paragraphs if p.strip()])
            return content
        
        # 대체: meta description
        return response.xpath('//meta[@property="og:description"]/@content').get()
    
    def extract_date(self, response):
        """발행일 추출"""
        date_str = (
            response.xpath('//meta[@property="article:published_time"]/@content').get() or
            response.css('time::attr(datetime)').get() or
            response.css('.publish-date::text').get()
        )
        
        if date_str:
            try:
                # ISO 8601 형식 파싱
                from dateutil import parser
                return parser.parse(date_str)
            except:
                pass
        
        return None
    
    def extract_category(self, response):
        """카테고리 추출"""
        category = (
            response.xpath('//meta[@property="article:section"]/@content').get() or
            response.css('.category::text').get() or
            response.css('[rel="category tag"]::text').get()
        )
        return category.strip() if category else None
    
    def extract_author(self, response):
        """작성자 추출"""
        author = (
            response.xpath('//meta[@property="article:author"]/@content').get() or
            response.xpath('//meta[@name="author"]/@content').get() or
            response.css('.author::text').get()
        )
        return author.strip() if author else None
