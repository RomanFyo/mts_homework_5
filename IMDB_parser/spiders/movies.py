from typing import Iterable, Any

import scrapy

import re

class MoviesSpider(scrapy.Spider):
    name = "movies"

    def start_requests(self) -> Iterable[Any]:
        URL ="https://ru.wikipedia.org/w/index.php?title=Категория:Фильмы_по_алфавиту&from=А"
        yield scrapy.Request(URL, callback=self.parse_links)

    def parse_links(self, response):
        # сбор ссылок на фильмы со всей страницы
        movie_links = response.css("div.mw-category-group > ul > li > a::attr(href)").getall()

        # переход по каждой из ссылок и парсинг информации о фильме
        for link in movie_links:
            yield response.follow(link, callback=self.parse_movie)

        # переход на следующую страницу
        navigation_links = response.css("""div[id="mw-pages"] > a::attr(href)""").getall()
        if len(navigation_links) == 4:
            yield response.follow(navigation_links[-1], callback=self.parse_links)

    def parse_movie(self, response):
        selector = response.css("table.infobox")

        # получение названия фильма
        title = selector.css("table > tbody > tr > th::text").get()

        # получение остальных атрибутов фильма (self._filter_values делается для того,
        # чтобы избавиться от фиктивных строк, которые появляются при выборе по тегам)
        genres, directors, country, year, imdb_link = [None] * 5
        rows = selector.css("table > tbody > tr")
        for row in rows:
            property = "".join(row.css("th ::text").getall())
            if "Жанр" in property:
                genres = row.css("td a::text, td span::text").getall()
                genres = ", ".join(self._filter_values(genres))
            elif "Режиссёр" in property:
                directors = row.css("td a::text, td span::text").getall()
                directors = ", ".join(self._filter_values(directors))
            elif "Стран" in property:
                country = row.css("td a::text, td span::text").getall()
                country = ", ".join(self._filter_values(country))
            elif "Год" in property:
                year = row.css("td a::text, td span::text, td::text").getall()
                year = [
                    year.strip() for year in self._filter_values(year) \
                    if re.match(r".*\d{4}.*", year.strip(), flags=re.DOTALL)
                ][0]
            elif "IMDb" in property:
                imdb_link = row.css("td a::attr(href)").get()

        movie_data = {
            "title": title,
            "genre(s)": genres,
            "director(s)": directors,
            "country(ies)": country,
            "year": year,
        }

        if imdb_link is None:  # в случае, если ссылки на imdb в википедии нет, то не парсим рейтинг
            yield movie_data
        else:
            yield response.follow(imdb_link, callback=self.parse_imdb_rating, meta={"movie": movie_data})

    def parse_imdb_rating(self, response):
        movie_data = response.meta["movie"]
        movie_data["imdb_rating"] = response.css(
            """div[data-testid="hero-rating-bar__aggregate-rating__score"] > span::text"""
        ).get()
        yield movie_data

    @staticmethod
    def _filter_values(lst):
        return [item for item in lst if re.match(r"[^\[\]]{3,}", item)]
