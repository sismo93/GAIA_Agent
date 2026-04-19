"""Central tool registry for Gaia V3 pipeline."""

from __future__ import annotations

from .tools import (
    serp,
    rank_data,
    flights,
    hotels,
    maps,
    generate_final_answers,
    select_data,
    walmart,
    costco,
    target,
    aldi,
    carrefour,
    cars,
    etsy,
    evaluate_data,
    generate_structured_data,
    extract_data,
    # understand_image,
    hm,
    home_depot,
    ikea,
    # images,
    immoweb,
    leroymerlin,
    lidl,
    louisvuitton,
    manomano,
    mediamarkt,
    nike,
    scholar,
    tjmaxx,
    ubereats,
    web,
    youtube,
    zalando,
    zara,
    zillow,
    amazon,
)


TOOL_REGISTRY = {
    # Core tools
    "Search Engines (SERP)": serp.search,
    "rank_data": rank_data.rank_data,
    "Google Flights": flights.search,
    "Google Hotels": hotels.call,
    "Google Maps": maps.search_places,
    "generate_final_answers": generate_final_answers.generate_final_answers,
    "select_data": select_data.select_data,
    "evaluate_data": evaluate_data.evaluate_data,
    "generate_structured_data": generate_structured_data.generate_structured_data,
    "extract_data": extract_data.extract_data,
    # "understand_image": understand_image.understand_image,

    # Shopping tools
    "Walmart": walmart.search,
    "Costco": costco.search,
    "Target": target.search,
    "Aldi": aldi.search,
    "Carrefour": carrefour.search,
    "H&M": hm.search,
    "Home Depot": home_depot.search,
    "IKEA": ikea.search,
    "Leroy Merlin": leroymerlin.search,
    "Lidl": lidl.search,
    "Louis Vuitton": louisvuitton.search,
    "Manomano": manomano.search,
    "MediaMarkt": mediamarkt.search,
    "Nike": nike.search,
    "TJ Maxx": tjmaxx.search,
    "Zalando": zalando.search,
    "Zara": zara.search,
    "Amazon": amazon.search,

    # Travel & Food
    "Cars": cars.search,
    "UberEats": ubereats.search,

    # Real Estate
    "Zillow": zillow.search,
    "Immoweb": immoweb.search,

    # General
    "Etsy": etsy.search,
    # "Images": images.search,
    "Scholar": scholar.search,
    "Google Scholar": scholar.search,
    "Web": web.search,
    "YouTube": youtube.search,
}

__all__ = ["TOOL_REGISTRY"]
