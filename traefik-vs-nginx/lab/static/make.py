"""Writes page.html: a plain page of exactly 10 KB (10,240 bytes)."""
rows = "".join(f"<li>Product {i:03d}: one line of text for the page</li>\n" for i in range(1, 400))
page = "<!doctype html>\n<title>Shop</title>\n<ul>\n" + rows
end = "</ul>\n"
open("page.html", "w").write(page[: 10240 - len(end)] + end)
