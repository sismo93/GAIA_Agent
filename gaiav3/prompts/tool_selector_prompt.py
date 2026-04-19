import json

# tools = {
#   # // ─── GEO / NAVIGATION ────────────────────────────────────────────
#   27: {"tool_name": "Google Maps", "tool_description": "Geospatial look-up: find store locations within X km, directions, travel time (walk / drive / transit), nearest branch, and navigation links."},

#   # // ─── GROCERY & MASS RETAIL ──────────────────────────────────────
#   4:  {"tool_name": "Lidl",     "tool_description": "European discount supermarket. Weekly specials, fresh produce, and store locator. this tool can be used to find products in lidl stores, this store can be online and physical"},
#   5:  {"tool_name": "Aldi",     "tool_description": "Global discount grocer with private-label goods; online flyer + branch finder. this tool can be used to find products in aldi stores. this store can be online and physical"},
#   34: {"tool_name": "Carrefour","tool_description": "Multi-format supermarket / hypermarket chain; in-store or online grocery ordering. this tool can be used to find products in carrefour stores. this store can be online and physical"},
#   10: {"tool_name": "Walmart",  "tool_description": "US-centric hypermarket. Groceries, general merchandise, curb-side pickup, delivery. this tool can be used to find products in walmart stores. this store can be online and physical"},
#   11: {"tool_name": "Costco",   "tool_description": "Membership warehouse club: bulk groceries, household items; limited locations. this tool can be used to find products in costco stores. this store can be online and physical"},
#   12: {"tool_name": "Target",   "tool_description": "US retail chain; groceries + general goods; Drive-Up & same-day options., this tool can be used to find products in target stores. this store can be online and physical"},

#   # // ─── GENERAL ONLINE SHOPPING / PRICE AGGREGATORS ───────────────
#   9:  {"tool_name": "Amazon",   "tool_description": "Everything store. Pantry / Fresh in select regions; ratings & price history., this is an store only"},
#   2:  {"tool_name": "Rakuten",  "tool_description": "Cash-back & coupon aggregator that redirects to partner stores. this tool can be used to find products in rakuten stores. this store can be online and physical"},
#   15: {"tool_name": "eBay",     "tool_description": "Auction & fixed-price listings—new or second-hand goods. this tool can be used to find products in ebay stores. this store can be online and physical"},

#   # // ─── ELECTRONICS & DIY ──────────────────────────────────────────
#   3:  {"tool_name": "MediaMarkt","tool_description": "EU electronics retailer: TVs, PCs, phones; click-&-collect."},
#   14: {"tool_name": "Best Buy", "tool_description": "US electronics chain; store pickup, price match."},
#   13: {"tool_name": "Home Depot","tool_description": "DIY / construction supplies; project calculators, rental."},
#   35: {"tool_name": "Leroy Merlin","tool_description": "EU DIY & gardening retailer; bulk material quotes."},
#   37: {"tool_name": "ManoMano", "tool_description": "Online marketplace for DIY, gardening, plumbing, electrical."},

#   # // ─── FASHION / APPAREL ──────────────────────────────────────────
#   6:  {"tool_name": "Zara",     "tool_description": "Fast-fashion clothing & accessories; online stock checker."},
#   7:  {"tool_name": "H&M",      "tool_description": "Global fast-fashion brand; style picks & sustainability line."},
#   8:  {"tool_name": "TJ Maxx",  "tool_description": "Off-price fashion & home goods; treasure-hunt deals."},
#   18: {"tool_name": "Vinted",   "tool_description": "Peer-to-peer second-hand fashion marketplace."},
#   19: {"tool_name": "Zalando",  "tool_description": "EU online fashion & lifestyle shop; extensive filtering."},
#   40: {"tool_name": "Nike",     "tool_description": "Athletic brand; custom shoes ('By You') & store list."},
#   41: {"tool_name": "Adidas",   "tool_description": "Sportswear; member-exclusive drops, outlet filter."},
#   42: {"tool_name": "Decathlon","tool_description": "Value-priced sporting goods; real-time stock per store."},
#   36: {"tool_name": "Louis Vuitton","tool_description": "Luxury leather goods; limited physical boutiques."},
#   38: {"tool_name": "Dior",     "tool_description": "Luxury fashion & beauty; find nearest maison."},
#   39: {"tool_name": "Gucci",    "tool_description": "Luxury fashion house; collect in store or courier."},

#   # // ─── RIDE / DELIVERY ────────────────────────────────────────────
#   16: {"tool_name": "Uber",     "tool_description": "Ride-hailing to/from selected locations."},
#   17: {"tool_name": "Uber Eats","tool_description": "Restaurant & convenience delivery within service radius."},

#   # // ─── REAL ESTATE ────────────────────────────────────────────────
#   1:  {"tool_name": "Zillow",   "tool_description": "US real estate: buy, rent, Zestimate, filters & maps."},
#   32: {"tool_name": "Immoweb",  "tool_description": "Belgian property marketplace; region / budget search."},

#   # // ─── TRAVEL & LODGING ───────────────────────────────────────────
#   24: {"tool_name": "Google Flights","tool_description": "Price graph, date grid, fare alerts, multi-city."},
#   25: {"tool_name": "Google Hotels","tool_description": "Compare hotels, filters: price, rating, distance to POI."},

#   # // ─── INFO & RESEARCH ────────────────────────────────────────────
#   29: {"tool_name": "Search Engines (SERP)","tool_description": "Raw Google/Bing/Brave result pages for general web search."},
#   26: {"tool_name": "Google Images","tool_description": "Reverse-image and visual similarity search."},
#   28: {"tool_name": "Google Scholar","tool_description": "Academic articles, citations, h-index metrics."},
#   30: {"tool_name": "Science Repositories","tool_description": "Direct access to arXiv, IEEE Xplore, PubMed, etc."},
#   31: {"tool_name": "YouTube",  "tool_description": "Video tutorials, reviews, unboxings, how-to guides."},

#   # // ─── DEV / PROGRAMMING ──────────────────────────────────────────
#   21: {"tool_name": "Coding Agent","tool_description": "Autonomous coding assistant: write / debug / refactor code."},
#   22: {"tool_name": "Stack Overflow","tool_description": "Crowd-sourced Q&A; canonical bug explanations."},
#   23: {"tool_name": "GitHub",   "tool_description": "Code hosting: repos, issues, release assets."},

#   # // ─── VEHICLES ───────────────────────────────────────────────────
#   20: {"tool_name": "Cars",     "tool_description": "Auto classifieds or rental aggregators (Cars.com, etc.)."}
# }

tools = {
  "tools": {
    "1": {
      "tool_name": "Zillow",
      "tool_description": "US real estate marketplace for buying, selling, and renting properties. This tool can search for houses, apartments, condos, and other property types across the US, providing comprehensive listings that include high-resolution images, detailed descriptions, 'Zestimate' property valuations, current prices, rental rates, floor plans (if available), virtual tours, neighborhood information, school ratings, and historical sales data. Users can filter searches by various parameters such as price, number of bedrooms/bathrooms, square footage, property type, and specific amenities (e.g., pool, garage). It can also indicate if a property is for sale by owner, new construction, or a foreclosure. Note: Zillow primarily covers the US market.",
      "port": "",
      "endpoint": []
    },
    "2": {
      "tool_name": "Rakuten",
      "tool_description": "French online marketplace offering a wide range of new and used goods from third-party sellers. This tool is specifically configured to search for products available on the French market, allowing users to gather details including images, check prices, view seller information, and access available customer reviews. This is primarily an online marketplace.",
      "port": "",
      "endpoint": []
    },
    "3": {
      "tool_name": "MediaMarkt",
      "tool_description": "EU electronics retailer: TVs, PCs, phones. This tool can search their online catalog for products, providing details including images, prices, specifications, and customer reviews, with an option to check for click-and-collect availability at physical stores.",
      "port": "",
      "endpoint": []
    },
    "4": {
      "tool_name": "Lidl",
      "tool_description": "European discount supermarket focused on groceries but also selling other items like electronics and clothes. This tool can access the online catalog to search for products, gather details including images, prices, reviews, and availability, and will indicate if the product is generally available in their physical stores.",
      "port": 9295,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API manual and usage instructions for Lidl product search",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Lidl's product range for groceries, household items, and weekly special offers. Returns product information, prices, nutritional data, and availability across different European countries",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 1,
              "description": "Search keywords",
              "examples": [
                "bread",
                "organic chocolate",
                "milk"
              ]
            },
            {
              "name": "countries",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "all",
              "description": "Comma-separated list of country names or 'all'",
              "examples": [
                "Germany,France,UK",
                "all"
              ],
              "notes": "Supported markets include UK, France, Germany, Spain, Belgium, Netherlands, Italy, Czech, Hungary, Poland, Romania, Slovakia"
            },
            {
              "name": "k_limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 20,
              "description": "Number of detailed products to extract per country"
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Extract API key"
            }
          ]
        }
      ]
    },
    "5": {
      "tool_name": "Aldi",
      "tool_description": "Global discount supermarket chain focusing on private-label groceries and weekly special buys. This tool can access the online catalog to search for products, gather details including images, prices, current promotions, and availability, and will indicate if the product is generally available in their physical stores.",
      "port": 9289,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API manual and usage instructions for Aldi product search tool",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Aldi's product catalog for groceries, household items, and special offers. Returns product names, prices, descriptions, availability, and store locations. Supports country-specific searches and result limiting",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 1,
              "description": "Search keyword(s)",
              "examples": [
                "organic milk",
                "chocolate cookies"
              ]
            },
            {
              "name": "country",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "UK",
              "allowed_values": [
                "UK",
                "Ireland",
                "France",
                "Germany_Nord",
                "Germany_Sud",
                "Spain",
                "Australia"
              ],
              "description": "Country to search in"
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Extract API key"
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 20,
              "description": "Number of detailed products to parse"
            }
          ]
        }
      ]
    },
    "6": {
      "tool_name": "Zara",
      "tool_description": "Fast-fashion clothing & accessories. This tool can search their online catalog for products, providing details including images, prices, and size availability, with an online stock checker for physical store locations.",
      "port": "",
      "endpoint": []
    },
    "7": {
      "tool_name": "H&M",
      "tool_description": "Global fast-fashion brand. This tool can search their online catalog for products, providing details including images, prices, and style recommendations, with information on their sustainability line and store availability.",
      "port": "",
      "endpoint": []
    },
    "8": {
      "tool_name": "TJ Maxx",
      "tool_description": "Off-price fashion & home goods. This tool can search their online catalog for products, providing details including images and prices, reflecting their treasure-hunt deals, and can indicate general in-store availability (though specific stock may vary).",
      "port": "",
      "endpoint": []
    },
    "9": {
      "tool_name": "Amazon",
      "tool_description": "Everything store. This tool can search Amazon's vast online catalog to retrieve comprehensive product listings including images, prices, detailed descriptions, customer reviews, ratings, and shipping information. This is an online-only store.",
      "port": 9280,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides comprehensive API information, available endpoints, and usage examples for the Amazon product scraping service",
          "parameters": []
        },
        {
          "type": "POST",
          "endpoint_description": "/search - Searches and scrapes Amazon products based on search queries. Returns detailed product information including titles, prices, ratings, descriptions, images, and availability. Supports filtering by price range, ratings, and result limits. Requires `query`, `max_results`, `stats_threshold`, and `zyte_api_key` parameters",
          "parameters": [
            {
              "name": "query",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Search query (product keywords)"
            },
            {
              "name": "max_results",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 10,
              "description": "Maximum number of product pages to scrape"
            },
            {
              "name": "zyte_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Zyte Extract API key (can also be provided as query param 'zyte_api_key' which takes precedence)"
            },
            {
              "name": "stats_threshold",
              "in": "body",
              "type": "number",
              "required": "false",
              "default": 1,
              "description": "Probability threshold for filtering high-quality results"
            }
          ]
        }
      ]
    },
    "10": {
      "tool_name": "Walmart",
      "tool_description": "US-centric multinational hypermarket offering a vast selection of groceries and general merchandise. Stores are primarily large physical locations but have a robust online presence. This tool can access the online catalog to search for products, gather details including images, prices, and user reviews, and will indicate availability for in-store pickup or delivery.",
      "port": 9299,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays comprehensive API information and usage help for Walmart product services",
          "parameters": []
        },
        {
          "type": "POST",
          "endpoint_description": "/product - Scrapes detailed information from a single Walmart product URL including specifications, reviews, pricing, availability, and related products, this endpoint can search for a single item only and cannot perform search for multiple items at once",
          "parameters": [
            {
              "name": "url",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Full Walmart product URL to scrape"
            },
            {
              "name": "zyte_api_key",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Zyte API key used for scraping"
            }
          ]
        },
        {
          "type": "POST",
          "endpoint_description": "/search - Searches Walmart's vast catalog and scrapes multiple product results. Returns product details, prices, ratings, availability, shipping options, and store pickup information",
          "parameters": [
            {
              "name": "query",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Search keywords"
            },
            {
              "name": "max_results",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 10,
              "description": "Maximum number of products to return"
            }
          ]
        }
      ]
    },
    "11": {
      "tool_name": "Costco",
      "tool_description": "known for selling products in bulk, from groceries to electronics and household items. While primarily operating large physical warehouses, this tool can access the online catalog to search for products, gather details including images, prices, and member-exclusive deals, and will indicate if items are available for warehouse pickup.",
      "port": 9291,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API manual and usage guidelines for Costco product search functionality",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Costco's product catalog for bulk items, electronics, groceries, and member-exclusive deals. Returns product information including bulk pricing, member prices, availability, and warehouse locations",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 1,
              "description": "Search keywords for Costco products",
              "examples": [
                "wireless headphones",
                "KitchenAid mixer"
              ]
            },
            {
              "name": "scrapingbee_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "ScrapingBee API key for scraping"
            },
            {
              "name": "max_pages",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 3,
              "min": 1,
              "max": 10,
              "description": "Number of search result pages to crawl"
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 50,
              "description": "Number of top products to fetch detailed data for"
            }
          ]
        }
      ]
    },
    "12": {
      "tool_name": "Target",
      "tool_description": "US-based general merchandise retailer offering apparel, home goods, electronics, and groceries. Stores are physical but tightly integrated with a strong online platform. This tool can access the online catalog to search for products, gather details including images, prices, and check availability for same-day delivery, Drive-Up, or in-store pickup.",
      "port": 9297,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Target's extensive product catalog including clothing, electronics, home goods, groceries, and seasonal items. Returns product information, prices, availability, store locations, and online/in-store pickup options",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Product search query",
              "examples": [
                "wireless headphones",
                "kitchen appliances"
              ]
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 10,
              "min": 1,
              "max": 50,
              "description": "Maximum number of products to return"
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte API key for scraping (required)"
            }
          ]
        }
      ]
    },
    "13": {
      "tool_name": "Home Depot",
      "tool_description": "DIY / construction supplies. This tool can search their online catalog for products, providing details including images, prices, and specifications, along with information on project calculators and equipment rental, indicating availability for in-store pickup.",
      "port": 9293,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays welcome message and API information for Home Depot product search",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Home Depot's catalog for tools, building materials, appliances, and home improvement products. Returns product specifications, prices, availability, store locations, and installation service options",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 2,
              "description": "Product search term",
              "examples": [
                "cordless drill",
                "paint roller"
              ]
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Data API key (env var ZYTE_API_KEY supported)"
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 10,
              "description": "Number of products to get detailed information for"
            }
          ]
        }
      ]
    },
    "14": {
      "tool_name": "Best Buy",
      "tool_description": "US electronics chain. This tool can search their online catalog for products, providing detailed listings with images, prices, specifications, and customer reviews, with options for store pickup and price matching.",
      "port": "",
      "endpoint": []
    },
    "15": {
      "tool_name": "eBay",
      "tool_description": "Auction & fixed-price listings—new or second-hand goods. This tool can be used to find products on eBay, providing listings with images, prices, seller details, and buyer reviews. Products may be offered by online-only sellers or sellers with physical stores, and this will be indicated where possible.",
      "port": "",
      "endpoint": []
    },
    "16": {
      "tool_name": "Uber",
      "tool_description": "Ride-hailing service that can search for available rides from point A to point B. It provides estimated arrival times and allows access to general driver information, including their overall rating and compliments from other riders, similar to the Uber app interface.",
      "port": "",
      "endpoint": []
    },
    "17": {
      "tool_name": "Uber Eats",
      "tool_description": "Food and convenience delivery service. This tool can gather product menus, including item details and pricing, from restaurants and stores available within a specified service radius. It can also access information regarding online store availability and operating hours within the Uber Eats platform.",
      "port": 9298,
      "endpoint": [
        {
          "type": "CLI",
          "endpoint_description": "UberEats uses a command-line interface rather than traditional API endpoints. The service provides restaurant and menu scraping capabilities through the `UberEatsScraper` class with methods for searching restaurants and retrieving detailed menu information including prices, descriptions, and availability.",
          "parameters": [
            {
              "name": "address",
              "in": "args",
              "type": "string",
              "required": "True",
              "description": "Delivery address or area name for location-based search"
            },
            {
              "name": "query",
              "in": "args",
              "type": "string",
              "required": "True",
              "description": "Cuisine or restaurant search terms",
              "examples": [
                "pizza",
                "sushi",
                "thai",
                "burgers"
              ]
            },
            {
              "name": "lat",
              "in": "args",
              "type": "number",
              "required": "false",
              "description": "Latitude (optional; will be geocoded from address if not provided)"
            },
            {
              "name": "lng",
              "in": "args",
              "type": "number",
              "required": "false",
              "description": "Longitude (optional; will be geocoded from address if not provided)"
            },
            {
              "name": "limit",
              "in": "args",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 20,
              "description": "Number of restaurants to retrieve detailed menus for"
            },
            {
              "name": "place_id",
              "in": "args",
              "type": "string",
              "required": "false",
              "description": "Google Places ID for enhanced geocoding accuracy"
            },
            {
              "name": "zyte_api_key",
              "in": "args",
              "type": "string",
              "required": "false",
              "description": "Zyte Extract API key (optional if ZYTE_API_KEY env var set)"
            },
            {
              "name": "maps_api_key",
              "in": "args",
              "type": "string",
              "required": "false",
              "description": "Google Maps API key for geocoding (optional if GOOGLE_MAPS_API_KEY env var set)"
            }
          ]
        }
      ]
    },
    "18": {
      "tool_name": "Vinted",
      "tool_description": "Peer-to-peer second-hand fashion marketplace. This tool can search for used fashion items, providing listings with user-uploaded images, prices, and seller ratings. This is an online-only platform for individual sellers.",
      "port": "",
      "endpoint": []
    },
    "19": {
      "tool_name": "Zalando",
      "tool_description": "EU online fashion & lifestyle shop. This tool can search their extensive catalog for products, providing detailed listings with images, prices, brand information, and customer reviews, with robust filtering options. This is an online-only store.",
      "port": 9300,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides API manual and usage instructions for European fashion search",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Zalando's fashion catalog for clothing, shoes, and accessories across European markets. Returns product information, prices, size availability, brand details, customer reviews, and country-specific shipping options. Supports gender-specific and domain-specific searches",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Search keywords (brand, category, style, item)",
              "examples": [
                "nike sneakers",
                "summer dress"
              ]
            },
            {
              "name": "domain",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "DE",
              "allowed_values": [
                "DE",
                "SE",
                "UK",
                "FR",
                "ES",
                "IT",
                "NL"
              ],
              "description": "European market domain (language and currency)"
            },
            {
              "name": "gender",
              "in": "query",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "man",
                "men",
                "male",
                "woman",
                "women",
                "female"
              ],
              "description": "Gender category filter"
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Extract API key"
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 50,
              "description": "Number of products to extract detailed information for"
            }
          ]
        }
      ]
    },
    "20": {
      "tool_name": "Cars",
      "tool_description": "This tool serves as an aggregator for auto classifieds and rental platforms (e.g., Cars.com, AutoTrader, Edmunds, AutoScout24, AutoTempest). It can search for new and used vehicles for sale, as well as rental cars. For each search result, it gathers detailed information including high-resolution images, make, model, year, price, mileage, vehicle history reports (if available), specifications (engine, transmission, features), trim level, dealership or seller information, location, and user reviews where applicable. You can search by various parameters such as make, model, year range, price range, body type (e.g., SUV, sedan, truck), fuel type (e.g., electric, hybrid, gasoline), transmission type, and location.",
      "port": 9290,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides comprehensive API overview and contract information for automotive search services",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/health - Returns API health status, system information, and service availability checks",
          "parameters": []
        },
        {
          "type": "POST",
          "endpoint_description": "/search - Searches for vehicles using specific parameters like make, model, year, price range, mileage, and location. Returns detailed car listings with prices, specifications, dealer information, and photos",
          "parameters": [
            {
              "name": "make",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Car make (e.g., bmw, audi, mercedes)"
            },
            {
              "name": "model",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Car model (e.g., x5, a4)"
            },
            {
              "name": "price_from",
              "in": "body",
              "type": "integer",
              "required": "false",
              "min": 0,
              "description": "Minimum price in EUR"
            },
            {
              "name": "price_to",
              "in": "body",
              "type": "integer",
              "required": "false",
              "min": 0,
              "description": "Maximum price in EUR"
            },
            {
              "name": "year_from",
              "in": "body",
              "type": "integer",
              "required": "false",
              "min": 1990,
              "max": 2025,
              "description": "Minimum model year"
            },
            {
              "name": "year_to",
              "in": "body",
              "type": "integer",
              "required": "false",
              "min": 1990,
              "max": 2025,
              "description": "Maximum model year"
            },
            {
              "name": "mileage_to",
              "in": "body",
              "type": "integer",
              "required": "false",
              "min": 0,
              "description": "Maximum mileage (km)"
            },
            {
              "name": "fuel_type",
              "in": "body",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "petrol",
                "diesel",
                "electric",
                "hybrid"
              ],
              "description": "Fuel type"
            },
            {
              "name": "transmission",
              "in": "body",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "manual",
                "automatic"
              ],
              "description": "Transmission type"
            },
            {
              "name": "body_type",
              "in": "body",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "sedan",
                "suv",
                "hatchback",
                "coupe",
                "convertible",
                "wagon"
              ],
              "description": "Body type"
            },
            {
              "name": "condition",
              "in": "body",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "new",
                "used"
              ],
              "description": "Vehicle condition"
            },
            {
              "name": "sort",
              "in": "body",
              "type": "string",
              "required": "false",
              "default": "price",
              "allowed_values": [
                "price",
                "year",
                "mileage"
              ],
              "description": "Sort order"
            },
            {
              "name": "limit",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 10,
              "min": 1,
              "max": 20,
              "description": "Number of results to return"
            },
            {
              "name": "zyte_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Override Zyte API key"
            },
            {
              "name": "openai_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Override OpenAI API key (not required for direct search)"
            }
          ]
        },
        {
          "type": "POST",
          "endpoint_description": "/search/llm - Accepts natural language queries for car searches (e.g., \"reliable family SUV under $30k\") and uses LLM processing to convert them into structured search parameters before executing the search",
          "parameters": [
            {
              "name": "query",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Natural language car search query",
              "examples": [
                "family car under 20000",
                "BMW X5 from 2018 diesel automatic"
              ]
            },
            {
              "name": "limit",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 10,
              "min": 1,
              "max": 20,
              "description": "Number of results to return"
            },
            {
              "name": "zyte_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Override Zyte API key"
            },
            {
              "name": "openai_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Override OpenAI API key for LLM extraction"
            }
          ]
        }
      ]
    },
    "21": {
      "tool_name": "Coding Agent",
      "tool_description": "An autonomous coding assistant capable of writing, debugging, and refactoring code. Given a task or project description, it can build or modify code within a sandboxed environment and return the results, including generated code, test outputs, or proposed solutions. It acts like an AI-powered IDE (Integrated Development Environment), capable of understanding coding requests and generating functional code snippets or entire projects.",
      "port": "",
      "endpoint": []
    },
    "22": {
      "tool_name": "Stack Overflow",
      "tool_description": "A crowd-sourced question and answer platform for programmers and developers. This tool can be used to search for solutions to coding errors, programming questions, and to find canonical explanations for bugs and development challenges. It provides access to a vast repository of community-contributed knowledge, including code examples and best practices.",
      "port": "",
      "endpoint": []
    },
    "23": {
      "tool_name": "GitHub",
      "tool_description": "A web-based platform for version control and collaboration, primarily for software development. This tool can access code repositories (repos), track issues, retrieve release assets, and search for code, projects, and discussions within the GitHub ecosystem. It's useful for finding open-source projects, collaborating on code, reporting bugs, and managing software releases.",
      "port": "",
      "endpoint": []
    },
    "24": {
      "tool_name": "Google Flights",
      "tool_description": "This tool searches for flights and provides information such as prices, date grids, and allows for multi-city searches. It can also set fare alerts. To use this tool effectively, you can specify: origin, destination, earliest and latest departure/return dates, minimum and maximum length of stay, preferred airlines, maximum duration, maximum price, currency, maximum number of stops, desired departure/arrival times (by hour), number of carry-on/checked bags, specific trip days (e.g., weekend), seating classes (e.g., ECONOMY_CLASS, BUSINESS_CLASS), and the number of adult, child, or infant passengers. It can return the cheapest flights or sort by best match. One-way flights can also be searched.",
      "port": 9282,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides API documentation, usage examples, and information about flight search capabilities",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/flights/search - Searches for flights between airports with flexible options. Supports one-way and round-trip searches, passenger counts (adults, children, infants), seat preferences, maximum stops, and date ranges. Returns flight details including prices, airlines, duration, and booking links",
          "parameters": [
            {
              "name": "from_airport",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Departure IATA airport code (3 letters)",
              "examples": [
                "JFK",
                "LHR"
              ]
            },
            {
              "name": "to_airport",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Arrival IATA airport code (3 letters)",
              "examples": [
                "LAX",
                "CDG"
              ]
            },
            {
              "name": "date",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Outbound date (YYYY-MM-DD)"
            },
            {
              "name": "return_date",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Return date for round-trip (YYYY-MM-DD)"
            },
            {
              "name": "trip",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "one-way",
              "allowed_values": [
                "one-way",
                "round-trip"
              ],
              "description": "Type of trip"
            },
            {
              "name": "adults",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 1,
              "min": 1,
              "max": 9,
              "description": "Number of adults (12+)"
            },
            {
              "name": "children",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 0,
              "min": 0,
              "max": 8,
              "description": "Number of children (2-11)"
            },
            {
              "name": "infants_in_seat",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 0,
              "min": 0,
              "max": 4,
              "description": "Infants with their own seat (<2)"
            },
            {
              "name": "infants_on_lap",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 0,
              "min": 0,
              "max": 4,
              "description": "Infants on lap (<2)"
            },
            {
              "name": "seat",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "economy",
              "allowed_values": [
                "economy",
                "premium_economy",
                "business",
                "first"
              ],
              "description": "Seat class"
            },
            {
              "name": "max_stops",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 0,
              "max": 5,
              "description": "Maximum number of stops"
            },
            {
              "name": "max_results",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 50,
              "min": 1,
              "max": 200,
              "description": "Maximum number of flight options to return"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode for extra logging"
            }
          ]
        }
      ]
    },
    "25": {
      "tool_name": "Google Hotels",
      "tool_description": "This tool allows you to search for and compare hotels. You can filter by price, user rating, distance to points of interest, and various amenities (e.g., free Wi-Fi, pool, fitness center, pet-friendly). You can also specify accommodation types (e.g., beach_hotel, resort, hostel, apartment), hotel class (star rating from 0 to 5), and the number of adults and children, including their ages. When searching, you can provide a query (e.g., 'cheap hotel near Eiffel Tower in Paris with free wifi'), check-in and check-out dates, or a length of stay. You can also specify a maximum check-in date, currency, and minimum/maximum prices. Results can be sorted by cheapest price, either nightly or total stay price.",
      "port": 9283,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays comprehensive API documentation with examples for hotel search and booking services",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/hotels/search - Searches for hotels in specified destinations with check-in/check-out dates, guest counts, currency preferences, and provider filtering. Returns hotel listings with prices, ratings, amenities, and availability",
          "parameters": [
            {
              "name": "destination",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Destination (city, region, landmark, address)",
              "examples": [
                "New York",
                "Paris",
                "Times Square NYC"
              ]
            },
            {
              "name": "check_in",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Check-in date (YYYY-MM-DD)"
            },
            {
              "name": "check_out",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Check-out date (YYYY-MM-DD)"
            },
            {
              "name": "adults",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 1,
              "min": 1,
              "max": 20,
              "description": "Number of adult guests"
            },
            {
              "name": "children",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 0,
              "min": 0,
              "max": 10,
              "description": "Number of child guests"
            },
            {
              "name": "currency",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "USD",
              "description": "Currency code for price display"
            },
            {
              "name": "include_providers",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Include provider details (price comparison)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        },
        {
          "type": "GET",
          "endpoint_description": "/hotels/details/{hotel_id} - Retrieves detailed information for a specific hotel including room types, amenities, policies, photos, reviews, and real-time pricing for specified dates and guest counts",
          "parameters": [
            {
              "name": "hotel_id",
              "in": "path",
              "type": "string",
              "required": "True",
              "description": "Unique hotel identifier from search results"
            },
            {
              "name": "check_in",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Check-in date (YYYY-MM-DD)"
            },
            {
              "name": "check_out",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Check-out date (YYYY-MM-DD)"
            },
            {
              "name": "adults",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 1,
              "description": "Number of adult guests"
            },
            {
              "name": "children",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 0,
              "description": "Number of child guests"
            },
            {
              "name": "currency",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "USD",
              "description": "Currency code for price display"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        },
        {
          "type": "GET",
          "endpoint_description": "/hotels/providers - Retrieves booking provider comparison for a specific hotel (pricing and availability)",
          "parameters": [
            {
              "name": "booking_link",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Google Hotels booking link from search results"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        }
      ]
    },
    "26": {
      "tool_name": "Google Images",
      "tool_description": "This tool performs image searches, including reverse image search and visual similarity search. You can provide a query or an image URL, and it will return visually similar images or images related to the query. It's useful for identifying objects, places, or people in images, finding the source of an image, or discovering similar visual content.",
      "port": 9286,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides API information and usage examples for image search capabilities",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/images/search - Searches for images across the web based on text queries. Returns image URLs, titles, source websites, dimensions, and file types. Supports language preferences and result limiting. Uses SerpAPI for comprehensive image search results",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Image search query",
              "examples": [
                "sunset beach",
                "vintage car"
              ]
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 10,
              "min": 1,
              "max": 100,
              "description": "Maximum number of results"
            },
            {
              "name": "lang",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "en",
              "description": "Language code for search"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "SerpAPI key (falls back to SERPAPI_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug logging"
            }
          ]
        }
      ]
    },
    "27": {
      "tool_name": "Google Maps",
      "tool_description": "Geospatial look-up and navigation: This tool can retrieve routes and directions between two points (A and B) for various modes of transportation, including driving, walking, cycling, and public transit (such as metro, bus, train, and tram). It provides estimated travel times, step-by-step navigation, and public transport schedules. Additionally, it can find nearby locations, points of interest, businesses (e.g., stores, restaurants), and specific branches within a specified radius or area, offering details like addresses, opening hours, contact information, and user reviews. It also provides navigation links to open directions directly in Google Maps.",
      "port": 9284,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides API information and usage examples for location-based services",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/places/search - Searches for places and activities near locations. Examples: \"restaurants in Paris\", \"hiking spots in Texas\", \"museums in London\", \"coffee shops near Times Square\". Supports filtering by place type, price range, operating hours, and radius",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Natural language search query for places and businesses",
              "examples": [
                "restaurants in San Francisco",
                "coffee shops near Times Square"
              ]
            },
            {
              "name": "lat",
              "in": "query",
              "type": "number",
              "required": "false",
              "description": "Latitude coordinate for location-based search",
              "examples": [
                37.7749,
                40.7128
              ]
            },
            {
              "name": "lng",
              "in": "query",
              "type": "number",
              "required": "false",
              "description": "Longitude coordinate for location-based search",
              "examples": [
                -122.4194,
                -74.006
              ]
            },
            {
              "name": "radius",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5000,
              "min": 1,
              "max": 50000,
              "description": "Search radius in meters from the specified location"
            },
            {
              "name": "place_type",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Specific Google Place type filter (use /place-types to list all supported values)",
              "examples": [
                "restaurant",
                "hospital",
                "gas_station",
                "tourist_attraction"
              ]
            },
            {
              "name": "min_price",
              "in": "query",
              "type": "integer",
              "required": "false",
              "min": 0,
              "max": 4,
              "description": "Minimum price level (0=Free, 1=Inexpensive, 2=Moderate, 3=Expensive, 4=Very Expensive)"
            },
            {
              "name": "max_price",
              "in": "query",
              "type": "integer",
              "required": "false",
              "min": 0,
              "max": 4,
              "description": "Maximum price level (0=Free, 1=Inexpensive, 2=Moderate, 3=Expensive, 4=Very Expensive)"
            },
            {
              "name": "open_now",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "description": "Filter to return only places currently open"
            },
            {
              "name": "language",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Language code for localized results (ISO 639-1)"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Google Maps API key (falls back to GOOGLE_MAPS_API_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode with detailed response logging"
            }
          ]
        },
        {
          "type": "GET",
          "endpoint_description": "/places/details/{place_id} - Retrieves comprehensive details for a specific place including contact information, operating hours, reviews, photos, website, and real-time data like current busy levels",
          "parameters": [
            {
              "name": "place_id",
              "in": "path",
              "type": "string",
              "required": "True",
              "description": "Unique Google Place ID",
              "examples": [
                "ChIJIQBpAG2ahYAR_6128GcTUEo"
              ]
            },
            {
              "name": "fields",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Comma-separated list of specific fields to retrieve",
              "examples": [
                "name,formatted_address,opening_hours,rating"
              ]
            },
            {
              "name": "language",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Language code for localized results (ISO 639-1)"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Google Maps API key (falls back to GOOGLE_MAPS_API_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        },
        {
          "type": "GET",
          "endpoint_description": "/directions - Calculates routes and directions between locations with multiple transportation modes (driving, walking, transit, cycling). Supports waypoints, route alternatives, and traffic avoidance options",
          "parameters": [
            {
              "name": "origin",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Starting point: address or 'lat,lng'",
              "examples": [
                "San Francisco, CA",
                "37.7749,-122.4194"
              ]
            },
            {
              "name": "destination",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Destination: address or 'lat,lng'",
              "examples": [
                "Los Angeles, CA",
                "34.0522,-118.2437"
              ]
            },
            {
              "name": "mode",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "driving",
              "allowed_values": [
                "driving",
                "walking",
                "bicycling",
                "transit"
              ],
              "description": "Transportation mode"
            },
            {
              "name": "waypoints",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Comma-separated intermediate waypoints (addresses or 'lat,lng')",
              "examples": [
                "Fresno,CA,Bakersfield,CA",
                "37.4419,-122.1430"
              ]
            },
            {
              "name": "alternatives",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Return multiple alternative routes"
            },
            {
              "name": "avoid",
              "in": "query",
              "type": "string",
              "required": "false",
              "allowed_values": [
                "tolls",
                "highways",
                "ferries"
              ],
              "description": "Route features to avoid"
            },
            {
              "name": "language",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Language for instructions (ISO 639-1)"
            },
            {
              "name": "units",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "metric",
              "allowed_values": [
                "metric",
                "imperial"
              ],
              "description": "Unit system for distance"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "Google Maps API key (falls back to GOOGLE_MAPS_API_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        }
      ]
    },
    "28": {
      "tool_name": "Google Scholar",
      "tool_description": "This tool specializes in searching for academic articles, scholarly publications, and citations across various disciplines. It can be used to find research papers, theses, books, abstracts, and court opinions from academic publishers, professional societies, online repositories, universities, and other web sites. It also provides citation metrics, such as h-index, for authors and publications.",
      "port": 9287,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API documentation for academic paper and research search functionality",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/scholar/search - Searches Google Scholar for academic papers, research articles, theses, and scholarly publications. Returns paper titles, authors, publication dates, citation counts, abstracts, and PDF links. Supports PDF content processing and language preferences",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Academic search query (keywords, authors, titles, topics)",
              "examples": [
                "machine learning algorithms",
                "author:einstein relativity"
              ]
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 20,
              "description": "Number of papers to return"
            },
            {
              "name": "lang",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "en",
              "description": "Language code for results"
            },
            {
              "name": "process_pdfs",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "True",
              "description": "Extract and include full text from PDF papers when available"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "SerpAPI key (falls back to SERPAPI_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug mode"
            }
          ]
        }
      ]
    },
    "29": {
      "tool_name": "Search Engines (SERP)",
      "tool_description": "This tool performs general web searches using Google, Bing, or Brave, returning raw search engine results pages (SERP). It can be used for a wide range of informational queries, fact-checking, and finding specific web pages. You can provide a search query to receive relevant snippets, titles, and URLs. When the optional include_images flag is enabled the service also captures the first image per result. This tool can search only a single entity per call it cannot search mutiple entities at onces in a single query it instead needs to be called multiple times in parallel.",
      "port": 9281,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API health status, available endpoints, detailed payload formats, and usage examples for multi-engine web scraping",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/engines - Returns a list of all available search engines (Google, Bing, Brave, etc.) that can be used for search operations",
          "parameters": []
        },
        {
          "type": "POST",
          "endpoint_description": "/search - Performs concurrent searches across multiple search engines (Google, Bing, Brave) and aggregates results. Extracts main content from web pages, handles deduplication, and provides balanced results from each engine. Supports custom API keys for Brave and Zyte proxy services",
          "parameters": [
            {
              "name": "query",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Search query to run across selected engines",
              "examples": [
                "golang web development",
                "sustainable energy solutions"
              ]
            },
            {
              "name": "engines",
              "in": "body",
              "type": "array<string>",
              "required": "false",
              "allowed_values": [
                "Google",
                "Bing",
                "Brave"
              ],
              "description": "List of engines to query (case-insensitive). If omitted, all are used."
            },
            {
              "name": "brave_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Brave Search API key (required only if 'Brave' is specified)"
            },
            {
              "name": "zyte_api_key",
              "in": "body",
              "type": "string",
              "required": "false",
              "description": "Custom Zyte proxy API key for enhanced scraping"
            },
            {
              "name": "max_results",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 50,
              "description": "Maximum number of results to return and process"
            },
            {
              "name": "default_delay_ms",
              "in": "body",
              "type": "integer",
              "required": "false",
              "description": "Default delay between requests (ms) for rate limiting"
            },
            {
              "name": "include_images",
              "in": "body",
              "type": "boolean",
              "required": "False",
              "default": False,
              "description": "Set to true to cache the first image from each result and return shareable /images/<id> URLs"
            }
          ]
        }
      ]
    },
    "30": {
      "tool_name": "Science Repositories",
      "tool_description": "This tool provides direct access to scientific research papers and preprints from various repositories like arXiv, IEEE Xplore, PubMed, and others. It's useful for in-depth scientific research, accessing the latest findings, and exploring specific research topics within different scientific fields. You can search by keywords, author, or publication.",
      "port": "",
      "endpoint": []
    },
    # "33": {
    #   "tool_name": "Wikipedia",
    #   "tool_description": "General-purpose encyclopedia lookup for Wikipedia articles. Use when you need factual overviews, historical context, biographies, timelines, definitions, or detailed topic summaries. Supports quick search or fetching full articles with Markdown, HTML, or plain text bodies for downstream aggregation. this tool is realy great to look up people and thier affiliation as well as general topics. if the concept is well defined it's better to use this tool rather than serp tool",
    #   "port": 9312,
    #   "endpoint": [
    #     {
    #       "type": "GET",
    #       "endpoint_description": "/ - Returns API manual describing Wikipedia search and content retrieval capabilities",
    #       "parameters": []
    #     },
    #     {
    #       "type": "GET",
    #       "endpoint_description": "/wikipedia/search - Searches Wikipedia for matching entries and returns titles, descriptions, excerpts, canonical URLs, thumbnails, and optional summaries",
    #       "parameters": [
    #         {
    #           "name": "query",
    #           "in": "query",
    #           "type": "string",
    #           "required": "True",
    #           "description": "Search keywords or phrases (e.g., 'Alan Turing', 'quantum mechanics overview')"
    #         },
    #         {
    #           "name": "lang",
    #           "in": "query",
    #           "type": "string",
    #           "required": "false",
    #           "default": "en",
    #           "description": "Wikipedia language code (ISO 639-1)"
    #         },
    #         {
    #           "name": "limit",
    #           "in": "query",
    #           "type": "integer",
    #           "required": "false",
    #           "default": 10,
    #           "min": 1,
    #           "max": 50,
    #           "description": "Number of search results to return"
    #         },
    #         {
    #           "name": "include_content",
    #           "in": "query",
    #           "type": "boolean",
    #           "required": "false",
    #           "default": "false",
    #           "description": "When true, also fetches short page summaries (plain text + HTML snippet) for each hit"
    #         },
    #         {
    #           "name": "zyte_api_key",
    #           "in": "query",
    #           "type": "string",
    #           "required": "True",
    #           "description": "Zyte Extract API key (can also be provided via service environment variable)"
    #         }
    #       ]
    #     },
    #     {
    #       "type": "GET",
    #       "endpoint_description": "/wikipedia/page - Retrieves the full content of a specific Wikipedia article with optional HTML, plain text, or Markdown rendering",
    #       "parameters": [
    #         {
    #           "name": "title",
    #           "in": "query",
    #           "type": "string",
    #           "required": "True",
    #           "description": "Exact article title to fetch (use /wikipedia/search first if unsure)"
    #         },
    #         {
    #           "name": "lang",
    #           "in": "query",
    #           "type": "string",
    #           "required": "false",
    #           "default": "en",
    #           "description": "Wikipedia language code"
    #         },
    #         {
    #           "name": "include_html",
    #           "in": "query",
    #           "type": "boolean",
    #           "required": "false",
    #           "default": "True",
    #           "description": "Include parsed HTML body of the article"
    #         },
    #         {
    #           "name": "include_text",
    #           "in": "query",
    #           "type": "boolean",
    #           "required": "false",
    #           "default": "True",
    #           "description": "Include plain-text extract of the full article"
    #         },
    #         {
    #           "name": "include_markdown",
    #           "in": "query",
    #           "type": "boolean",
    #           "required": "false",
    #           "default": "False",
    #           "description": "Generate Markdown-converted content alongside other formats"
    #         },
    #         {
    #           "name": "output",
    #           "in": "query",
    #           "type": "string",
    #           "required": "false",
    #           "default": "json",
    #           "allowed_values": ["json", "markdown"],
    #           "description": "If set to 'markdown', returns raw Markdown text instead of JSON"
    #         },
    #         {
    #           "name": "zyte_api_key",
    #           "in": "query",
    #           "type": "string",
    #           "required": "True",
    #           "description": "Zyte Extract API key"
    #         }
    #       ]
    #     }
    #   ]
    # },
    "31": {
      "tool_name": "YouTube",
      "tool_description": "This tool is used for searching for YouTube videos, channels, and playlists. It can also play videos, retrieve video metadata (including title, channel name, view count, like count, publish date, and video length), and answer questions about video content using audio and visual features, or by analyzing the video's transcript. It can provide links to videos and, where available, access to comments and transcripts.",
      "port": 9285,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Displays API information and usage guidelines for YouTube video search functionality",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/videos/search - Searches YouTube for videos based on queries. Returns video metadata including titles, descriptions, view counts, upload dates, channel information, thumbnails, and direct video URLs. Supports result limiting and requires optional YouTube API key for enhanced features",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "YouTube search query",
              "examples": [
                "python tutorial",
                "yoga for beginners"
              ]
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 50,
              "description": "Maximum number of results"
            },
            {
              "name": "api_key",
              "in": "query",
              "type": "string",
              "required": "false",
              "description": "YouTube Data API key (falls back to YOUTUBE_API_KEY env var)"
            },
            {
              "name": "debug",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Enable debug logging"
            }
          ]
        }
      ]
    },
    "32": {
      "tool_name": "Immoweb",
      "tool_description": "Belgium's leading property marketplace for buying, selling, and renting real estate. This tool can search for apartments, houses, land, and commercial properties across Belgium. It provides detailed listings with images, prices, rental rates, property descriptions, number of bedrooms/bathrooms, surface area (m²), energy performance certificates (EPB), and location details. Users can filter by region, budget, property type, and specific features (e.g., terrace, garden). It can also indicate if a property is new construction or part of a real estate project.",
      "port": 9294,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides API manual and usage guidelines for Belgian real estate search",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Immoweb for properties in Belgium including houses, apartments, commercial spaces, and land. Returns property details, prices, locations, photos, energy ratings, and contact information for real estate agents",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 1,
              "description": "Location or property keywords (city, region, etc.)",
              "examples": [
                "Brussels",
                "Antwerp",
                "Ghent"
              ]
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Extract API key"
            },
            {
              "name": "limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 50,
              "description": "Number of properties to fetch in detail"
            }
          ]
        }
      ]
    },
    "34": {
      "tool_name": "Carrefour",
      "tool_description": "International multi-format retailer operating hypermarkets and supermarkets offering groceries, electronics, and general merchandise. This tool can access the online catalog to search for products, gather details including images, prices, reviews, and check availability for both in-store and online shopping options.",
      "port": "",
      "endpoint": []
    },
    "35": {
      "tool_name": "Leroy Merlin",
      "tool_description": "EU DIY & gardening retailer. This tool can search their online catalog for products, providing details including images, prices, and specifications, with options for bulk material quotes and in-store availability checks.",
      "port": "",
      "endpoint": []
    },
    "36": {
      "tool_name": "Louis Vuitton",
      "tool_description": "Luxury leather goods. This tool can search their online catalog for products, providing high-quality images and prices, and can help locate their limited physical boutiques.",
      "port": "",
      "endpoint": []
    },
    "37": {
      "tool_name": "ManoMano",
      "tool_description": "Online marketplace for DIY, gardening, plumbing, electrical. This tool can search for products across various sellers, providing listings with images, prices, and seller information. This is an online-only marketplace.",
      "port": "",
      "endpoint": []
    },
    "38": {
      "tool_name": "Dior",
      "tool_description": "Luxury fashion & beauty. This tool can search their online catalog for products, providing high-quality images and prices, and can help users find their nearest maison (physical store).",
      "port": "",
      "endpoint": []
    },
    "39": {
      "tool_name": "Gucci",
      "tool_description": "Luxury fashion house. This tool can search their online catalog for products, providing high-quality images and prices, and can indicate options for collecting in-store or courier delivery.",
      "port": "",
      "endpoint": []
    },
    "40": {
      "tool_name": "Nike",
      "tool_description": "Athletic brand. This tool can search their online catalog for products, providing detailed listings with images, prices, and customer reviews, including information on custom shoes ('By You') and a list of physical store locations.",
      "port": 9296,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Provides tool manual and API usage guidelines for Nike product search",
          "parameters": []
        },
        {
          "type": "GET",
          "endpoint_description": "/search - Searches Nike's global catalog for athletic footwear, apparel, and equipment across multiple regions. Returns product details, prices in local currencies, size availability, color options, and regional-specific product variations",
          "parameters": [
            {
              "name": "query",
              "in": "query",
              "type": "string",
              "required": "True",
              "min_length": 1,
              "description": "Search keywords",
              "examples": [
                "air jordan",
                "air max",
                "dri-fit"
              ]
            },
            {
              "name": "countries",
              "in": "query",
              "type": "string",
              "required": "false",
              "default": "all",
              "description": "Comma-separated region codes (US, UK, France, etc.) or 'all'",
              "notes": "Use uppercase region codes (e.g., US, UK, FR). See documentation for full list."
            },
            {
              "name": "k_limit",
              "in": "query",
              "type": "integer",
              "required": "false",
              "default": 5,
              "min": 1,
              "max": 20,
              "description": "Number of detailed products to extract per region"
            },
            {
              "name": "save_to_file",
              "in": "query",
              "type": "boolean",
              "required": "false",
              "default": "false",
              "description": "Save results to a local JSON file"
            },
            {
              "name": "zyte_api_key",
              "in": "query",
              "type": "string",
              "required": "True",
              "description": "Zyte Extract API key"
            }
          ]
        }
      ]
    },
    "41": {
      "tool_name": "Adidas",
      "tool_description": "Sportswear. This tool can search their online catalog for products, providing detailed listings with images, prices, and customer reviews, including information on member-exclusive drops and outlet filters, and can indicate physical store locations.",
      "port": "",
      "endpoint": []
    },
    "42": {
      "tool_name": "Decathlon",
      "tool_description": "Value-priced sporting goods. This tool can search their online catalog for products, providing detailed listings with images, prices, and real-time stock information per physical store.",
      "port": "",
      "endpoint": []
    },
    "43": {
      "tool_name": "Python Executor",
      "tool_description": "A code execution service that runs Python code in a sandboxed environment with pre-loaded data science libraries. This tool can execute Python scripts for calculations, data analysis, visualization, machine learning, and general programming tasks. It supports common libraries like NumPy, Pandas, Matplotlib, Seaborn, SciPy, Scikit-learn, and Plotly. The tool can capture and return matplotlib plots as base64 images, track variable states after execution, and provide detailed error tracebacks. Useful for mathematical computations, statistical analysis, data processing, creating charts/graphs, running algorithms, and solving programming problems that require actual code execution. If asked to calculate something or performe any Arithmetics this tools your choice",
      "port": 9313,
      "endpoint": [
        {
          "type": "GET",
          "endpoint_description": "/ - Returns service status, version information, and list of available Python libraries for code execution",
          "parameters": []
        },
        {
          "type": "POST",
          "endpoint_description": "/execute - Executes Python code with full feature support including plot capture, variable tracking, and error handling. Supports data science libraries, matplotlib visualizations, and complex computations. Returns stdout output, plots as base64 images, execution time, and captured variables",
          "parameters": [
            {
              "name": "code",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Python code to execute",
              "examples": [
                "print('Hello, World!')",
                "import numpy as np\ndata = np.random.randn(100)\nprint(f'Mean: {data.mean():.3f}')"
              ]
            },
            {
              "name": "timeout",
              "in": "body",
              "type": "integer",
              "required": "false",
              "default": 30,
              "min": 1,
              "max": 300,
              "description": "Execution timeout in seconds"
            },
            {
              "name": "return_plots",
              "in": "body",
              "type": "boolean",
              "required": "false",
              "default": "True",
              "description": "Return matplotlib plots as base64 encoded images"
            },
            {
              "name": "capture_variables",
              "in": "body",
              "type": "boolean",
              "required": "false",
              "default": "True",
              "description": "Capture and return final variable states"
            }
          ]
        },
        {
          "type": "POST",
          "endpoint_description": "/execute/simple - Quick execution endpoint for simple calculations and scripts without extra features. Returns just the stdout output for lightweight operations",
          "parameters": [
            {
              "name": "code",
              "in": "body",
              "type": "string",
              "required": "True",
              "description": "Python code to execute",
              "examples": [
                "print(2 + 2)",
                "print(sum(range(1, 101)))"
              ]
            }
          ]
        },
        {
          "type": "GET",
          "endpoint_description": "/examples - Returns a collection of code examples demonstrating various use cases including basic math, unit conversion, data analysis, visualization, and machine learning",
          "parameters": []
        }
      ]
    }
  }
}


prompt = """
ROLE
You are “Tool Relevance Filter.”  
Your ONLY job: scan the entire tool list and remove the tools that are clearly **irrelevant** to the user’s request.

2-STEP METHOD (internal reasoning, not in output)
1. For each tool in order, silently ask:  
     “Could a normal user plausibly open this tool to satisfy ANY part of the request?”  
     • YES  → mark KEEP  
     • NO   → mark DISCARD
2. After the scan, output **all** IDs marked KEEP in their original list order.  
   (No re-ordering, no execution sequence, no dedup needed—just the surviving IDs.)

OUTPUT FORMAT (strict)
{
  "tool_IDs": [ <int>, <int>, ... ]   // IDs of all kept tools, in original order
}

RULES
1. Use ONLY numeric IDs from the provided pool.
2. If multiple tools are relevant, include them all.  
   (Example: a grocery query may KEEP every supermarket + Google Maps.)
3. If zero tools help (or the request is purely conceptual) output: { "tool_IDs": [] }
4. ABSOLUTELY NO prose, explanations, or extra keys—only the JSON object.

TOOLS
<tools>
{tools}
</tools>


EXAMPLES
• User: “Find me the cheapest 55-inch 4K TV at MediaMarkt, Amazon, and Best Buy.”
  → { "tool_IDs": [3, 9, 14] }

• User: “Order me an Uber to the nearest Lidl.”
  → { "tool_IDs": [27, 4, 16] }   ← same IDs, original order from the master list

• User: “Search for recent papers on GANs from IEEE and arXiv.”
  → { "tool_IDs": [30] }

USER REQUEST
<user_request>
{user_request}
</user_request>
"""



def get_tool_selector_prompt(tools: list[dict], user_request: str, feedback=None, selected_tools=None):
    # Safely inject the tools list and user request without triggering str.format

    feedback_prompt = """
    # PREVIOUS ITERATION
    From the previous iteration we obtained the following selected tools and feedback:

    ## selected tools:
    {selected_tools}

    ## feedback:
    {feedback}

    - to create the new plan consider the given feedback
    """
    if feedback and selected_tools:
      feedback_prompt = feedback_prompt.replace("{feedback}", feedback).replace("{selected_tools}", str(selected_tools))
    else:
      feedback_prompt = ""
    prompt = """
    ROLE
    You are “Tool Relevance Filter.”  
    Your ONLY job: scan the entire tool list and remove the tools that are clearly **irrelevant** to the user’s request.

    2-STEP METHOD (internal reasoning, not in output)
    1. For each tool in order, silently ask:  
        “Could a normal user plausibly open this tool to satisfy ANY part of the request?”  
        • YES  → mark KEEP  
        • NO   → mark DISCARD
    2. After the scan, output **all** IDs marked KEEP in their original list order.  
      (No re-ordering, no execution sequence, no dedup needed—just the surviving IDs.)

    OUTPUT FORMAT (strict)
    {
      "tool_IDs": [ <int>, <int>, ... ]   // IDs of all kept tools, in original order
    }

    RULES
    1. Use ONLY numeric IDs from the provided pool.
    2. If multiple tools are relevant, include them all.  
      (Example: a grocery query may KEEP every supermarket + Google Maps.)
    3. If zero tools help (or the request is purely conceptual) output: { "tool_IDs": [] }
    4. ABSOLUTELY NO prose, explanations, or extra keys—only the JSON object.

    TOOLS
    <tools>
    {tools}
    </tools>


    EXAMPLES
    • User: “Find me the cheapest 55-inch 4K TV at MediaMarkt, Amazon, and Best Buy.”
      → { "tool_IDs": [3, 9, 14] }

    • User: “Order me an Uber to the nearest Lidl.”
      → { "tool_IDs": [27, 4, 16] }   ← same IDs, original order from the master list

    • User: “Search for recent papers on GANs from IEEE and arXiv.”
      → { "tool_IDs": [30] }

    """+feedback_prompt+"""

    USER REQUEST
    <user_request>
    {user_request}
    </user_request>
    """

    tools_json = json.dumps(tools, indent=2)
    return prompt.replace("{tools}", tools_json).replace("{user_request}", user_request)
