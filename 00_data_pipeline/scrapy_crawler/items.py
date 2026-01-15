# -*- coding: utf-8 -*-
import scrapy


class NewsArticle(scrapy.Item):
    """뉴스 기사 아이템"""
    url = scrapy.Field()
    title = scrapy.Field()
    content = scrapy.Field()
    published_date = scrapy.Field()
    source = scrapy.Field()
    category = scrapy.Field()
    author = scrapy.Field()
    crawled_at = scrapy.Field()
