#!/usr/bin/env python3
"""A made-up recipe page with a very long story on top, for the recipe app to read. Usage: blog.py <out dir>"""
import json, sys
from pathlib import Path
o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
story = ["It was a rainy Tuesday when I first thought about lemons.", "But before I tell you about the cake, I have to tell you about the summer of 1998.", "My grandmother had a blue kitchen. Or maybe it was green. We argue about it every year.", "Lemons are yellow. I have always loved that about them.",
         "People often ask me: can I use limes? We will get to limes.", "First, let me tell you about our trip to the coast.", "The car broke down twice. There was no cake that day.", "Anyway, my neighbour has a dog called Biscuit, and Biscuit has opinions about cake.",
         "You may be wondering where the recipe is. So was my husband.", "Baking is a journey. This page is also a journey.", "I want to talk for a moment about butter.", "That was a lot about butter. Thank you for staying.", "Now, limes.", "Sign up to my newsletter for more thoughts on citrus."]
ing = ["200 g flour", "180 g sugar", "120 g soft butter", "3 eggs", "2 lemons, juice and zest", "2 tsp baking powder", "1 pinch of salt"]
steps = ["Heat the oven to 180 C (350 F).", "Beat the butter and sugar until pale, then beat in the eggs one at a time.", "Stir in the flour, baking powder, salt and lemon zest.", "Bake for 40 minutes, then pour the lemon juice over the warm cake."]
ld = {"@context": "https://schema.org", "@type": "Recipe", "name": "Lemon Cake", "image": ["http://blog/cake.jpg"], "description": "A simple lemon cake.", "recipeYield": "8 servings", "prepTime": "PT15M", "cookTime": "PT40M", "totalTime": "PT55M", "recipeIngredient": ing, "recipeInstructions": [{"@type": "HowToStep", "text": s} for s in steps]}
body = "".join(f"<p>{s}</p>" + ("<div class=ad>ADVERTISEMENT</div>" if i % 3 == 1 else "") for i, s in enumerate(story * 3))
(o / "index.html").write_text(f"""<!doctype html><html lang=en><meta charset=utf-8><title>The Best Lemon Cake Ever</title><meta name=viewport content="width=device-width"><script type="application/ld+json">{json.dumps(ld)}</script>
<style>body{{font:22px/1.7 Georgia,serif;max-width:720px;margin:0 auto;padding:40px 24px;color:#333;background:#fffdf8}}h1{{font-size:52px;line-height:1.1}}.ad{{background:#ececec;color:#777;font:700 22px sans-serif;letter-spacing:4px;text-align:center;padding:90px 0;margin:34px 0}}img{{width:100%;border-radius:8px}}</style>
<h1>The Best Lemon Cake Ever (My Family's Story)</h1><img src=cake.jpg>{body}<h2>Lemon Cake</h2><ul>{''.join(f'<li>{i}</li>' for i in ing)}</ul><ol>{''.join(f'<li>{s}</li>' for s in steps)}</ol></html>""")
print(sum(len(s.split()) for s in story * 3), "words before the recipe")
