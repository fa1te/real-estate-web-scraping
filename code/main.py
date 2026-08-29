from bs4 import BeautifulSoup
import pandas as pd
import requests
import time
import re


def scrape_page(page_number):
    url = f'https://www.sreality.cz/hledani/pronajem/byty/praha?strana={page_number}'

    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    listings = soup.find_all('a', href=re.compile(r'/detail/'))

    page_results = []

    for listing in listings:
        href = listing.get("href")
        full_url = "https://www.sreality.cz" + href

        paragraphs = listing.find_all('p', class_='css-d7upve')
        title = paragraphs[0].text
        clean_title = title.replace("\xa0", " ")
        address = paragraphs[1].text

        price_tag = listing.find('p', class_='css-abbpa2')
        price = price_tag.text if price_tag else None
        clean_price = price.replace("\xa0", " ") if price else None

        page_results.append({
            "href": full_url,
            "title": clean_title,
            "address": address,
            "price": clean_price
        })

    return page_results


def clean_data(df):
    df = df.drop_duplicates(ignore_index=True, subset="href")

    # errors='coerce' + Int64 instead of plain astype(int): if a listing's
    # price is written as text ("Dohodou" - negotiable) or the area couldn't
    # be parsed, we get NaN instead of crashing the whole script
    df['price_czk'] = pd.to_numeric(
        df['price'].str.replace(r'\D', '', regex=True), errors='coerce'
    ).astype('Int64')

    df['area_m2'] = pd.to_numeric(
        df['title'].str.extract(r'(\d+)\s*m²', expand=False), errors='coerce'
    ).astype('Int64')

    df['layout'] = df['title'].str.extract(r'(\d\+\w{1,2})')

    df.loc[df['title'].str.contains('bytu pokoje'), 'layout'] = 'pokoj'
    df.loc[df['title'].str.contains('a více'), 'layout'] = '6+'

    df['district'] = df['address'].str.extract(r'- (.+)$')
    df['district'] = df['district'].fillna('Praha (unspecified)')

    unmatched = df[df['layout'].isna()]
    if len(unmatched) > 0:
        print(f"Undefined layout for {len(unmatched)} rows:")
        print(unmatched[['title']])

    unpriced = df[df['price_czk'].isna()]
    if len(unpriced) > 0:
        print(f"Could not parse price for {len(unpriced)} rows:")
        print(unpriced[['title']])

    df = df.drop(columns=['title', 'address', 'price'])

    return df


if __name__ == "__main__":
    all_results = []

    for num in range(1, 11):
        print(f"--------------{num} page--------------")
        page_data = scrape_page(num)
        all_results.extend(page_data)
        time.sleep(2)

    print(f"All proceeded: {len(all_results)} results")

    df_raw = pd.DataFrame(all_results)
    df_raw.to_csv("../data/rentals.csv", index=False)

    df_clean = clean_data(df_raw)
    df_clean.to_csv("../data/rentals_clean.csv", index=False)

    print(f"Saved {len(df_clean)} cleaned listings to ../data/rentals_clean.csv")
