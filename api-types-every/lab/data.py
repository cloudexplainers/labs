"""The pizza shop's data: what the app's home screen, order and map are made from."""
PIZZAS = {i: {"id": i, "name": n, "price": p, "currency": "USD", "description": d, "ingredients": g, "allergens": a, "sizes_cm": [26, 32, 40], "calories": c,
              "spicy": s, "vegetarian": v, "image": f"/img/pizza-{i}.svg", "available": True, "updated_at": "2026-12-20T18:04:11Z"}
          for i, n, p, d, g, a, c, s, v in [
    (1, "Margherita", 11, "Tomato, mozzarella and a few leaves of basil.", ["tomato", "mozzarella", "basil", "olive oil"], ["milk", "gluten"], 820, 0, True),
    (2, "Funghi", 13, "Three kinds of mushroom and a little garlic.", ["tomato", "mozzarella", "mushroom", "garlic"], ["milk", "gluten"], 860, 0, True),
    (3, "Pepperoni", 14, "The one everybody orders. Crisp at the edges.", ["tomato", "mozzarella", "pepperoni"], ["milk", "gluten"], 1040, 1, False),
    (4, "Quattro Formaggi", 15, "Four cheeses and no apologies.", ["mozzarella", "gorgonzola", "parmesan", "fontina"], ["milk", "gluten"], 1180, 0, True),
    (5, "Veggie", 13, "Peppers, olives and red onion.", ["tomato", "mozzarella", "peppers", "olives", "onion"], ["milk", "gluten"], 790, 0, True),
    (6, "Hawaiian", 14, "Yes, with pineapple.", ["tomato", "mozzarella", "ham", "pineapple"], ["milk", "gluten"], 930, 0, False),
    (7, "Marinara", 10, "Tomato, garlic and oregano. No cheese at all.", ["tomato", "garlic", "oregano", "olive oil"], ["gluten"], 640, 0, True),
    (8, "Diavola", 15, "Hot salami and chilli oil.", ["tomato", "mozzarella", "hot salami", "chilli oil"], ["milk", "gluten"], 1090, 3, False)]}
RATINGS = {1: 4.6, 2: 4.4, 3: 4.8, 4: 4.5, 5: 4.3, 6: 3.9, 7: 4.2, 8: 4.7}
USER = {"id": 7, "first_name": "Sam", "last_name": "Rivers", "language": "en", "member_since": "2024-03-02", "marketing_emails": False,
        "addresses": [{"id": 1, "label": "Home", "street": "12 Mill Lane", "floor": "2"}, {"id": 2, "label": "Work", "street": "40 Dock Street", "floor": "5"}], "points": 120}
FAVOURITES = [3, 5, 8]
