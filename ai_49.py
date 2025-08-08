import requests
from bs4 import BeautifulSoup

def get_courses_from_url(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')

    courses = []
    # Пример для abit.itmo.ru: ищем по тегу и классу
    # Внимание: класс может измениться, проверьте через браузер к нужным элементам
    for tag in soup.find_all('div', class_='curriculum-block-content'):
        # Внутри ищем названия курсов (например, в <li> или <div>)
        items = tag.find_all(['li', 'div'])
        for i in items:
            text = i.get_text(strip=True)
            if text:
                courses.append(text)
    return courses

url_ai = 'https://abit.itmo.ru/program/master/ai'
url_ai_product = 'https://abit.itmo.ru/program/master/ai_product'

print("Программа 'AI':")
for c in get_courses_from_url(url_ai):
    print("-", c)

print("\nПрограмма 'AI Product':")
for c in get_courses_from_url(url_ai_product):
    print("-", c)
