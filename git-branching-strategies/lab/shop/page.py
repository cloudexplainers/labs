"""The page customers see, as plain HTML."""

STYLE = """
* { box-sizing: border-box } body { margin: 0; font: 22px/1.4 system-ui, sans-serif; background: #f4f1ea; color: #1d2433 }
header { background: #1d2433; color: #fff; padding: 20px 60px; display: flex; gap: 40px; align-items: center }
header b { font-size: 30px } nav span { margin-right: 30px; font-size: 22px }
main { max-width: 1040px; margin: 48px auto; background: #fff; border-radius: 20px; padding: 44px 52px; display: flex; gap: 56px }
.pic { width: 320px; height: 340px; border-radius: 16px; background: #dfe8f2; display: flex; align-items: center; justify-content: center }
.buy { flex: 1 } h1 { margin: 0 0 6px; font-size: 38px } .row { display: flex; justify-content: space-between; padding: 12px 0; font-size: 26px }
form { display: flex; gap: 14px; margin: 22px 0 } input { flex: 1; font: inherit; padding: 14px 18px; border: 2px solid #b9c1cf; border-radius: 12px }
button { font: inherit; font-weight: 700; padding: 14px 26px; border: 0; border-radius: 12px; background: #1f6feb; color: #fff }
.total { border-top: 3px solid #1d2433; font-size: 40px; font-weight: 800; padding-top: 18px } .tag { color: #5b6475 }
.new header { background: #14532d } .new h1 { color: #14532d } .field { border: 2px solid #b9c1cf; border-radius: 12px; padding: 12px 18px; margin: 12px 0; color: #5b6475 }
.pay { width: 100%; background: #15803d; font-size: 28px; margin-top: 18px }
"""
MUG = ('<svg width="220" height="220" viewBox="0 0 220 220"><path d="M40 50h110v110a26 26 0 0 1-26 26H66a26 26 0 0 1-26-26z" fill="#e2574c"/>'
       '<path d="M150 78h18a26 26 0 0 1 26 26v8a26 26 0 0 1-26 26h-18" fill="none" stroke="#e2574c" stroke-width="16"/>'
       '<path d="M40 50h110v18H40z" fill="#c8443a"/></svg>')


def render(nav, total, coupon, title="Checkout", one_page=False):
    links = "".join(f"<span>{n}</span>" for n in nav)
    applied = f'<div class="row tag"><span>Coupon {coupon}</span><span>20% off</span></div>' if coupon else ""
    more = f'<div class=field>Name</div><div class=field>Address</div><button class=pay>Pay ${total:.2f}</button>' if one_page else ""
    return (f"<!doctype html><html lang=en><meta charset=utf-8><title>{title}</title><style>{STYLE}</style>"
            f"<body class={'new' if one_page else 'old'}><header><b>Mug shop</b><nav>{links}</nav></header><main><div class=pic>{MUG}</div><div class=buy><h1>{title}</h1>"
            f'<div class=row><span>Mug</span><span>$20.00</span></div>{applied}'
            f'<form><input id=coupon name=coupon placeholder="Coupon code" autocomplete=off value="{coupon}"><button id=apply>Apply</button></form>'
            f'<div class="row total" id=total><span>You pay</span><span>${total:.2f}</span></div>{more}</div></main></html>')
