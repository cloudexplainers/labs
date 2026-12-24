#!/usr/bin/env python3
"""Writes the lease used in the long-document test: about 30 pages, with one answer spread over three places.

Section 9 gives the general rule, Addendum C changes it for Building B, and Section 4.3 changes the rent in March.
The fictional lease is written for this test, so neither model can have seen it before.
"""
import pathlib, textwrap

S = []
def sec(title, *paras):
    n = len(S) + 1
    S.append(f"SECTION {n}. {title.upper()}\n\n" + "\n\n".join(f"{n}.{i} {p}" for i, p in enumerate(paras, 1)))

sec("Parties and premises",
 "This Residential Lease Agreement (the \"Lease\") is made on August 15, 2026 between Harbor Row Residences (the \"Landlord\") and the person or persons who sign as tenant on the last page (the \"Tenant\").",
 "The Landlord rents to the Tenant the apartment identified on the signature page (the \"Apartment\"), which forms part of a property of three buildings known as Building A, Building B and Building C (together the \"Property\"). An apartment number begins with the letter of the building in which the apartment stands.",
 "The Apartment is rented together with the fixtures and appliances listed in Addendum A. Anything the Tenant finds in the Apartment that is not on that list belongs to the Landlord unless the Tenant can show otherwise.",
 "The floor area quoted in any advertisement is approximate. A difference between the advertised and the measured area does not change the rent.")
sec("Term",
 "The term of this Lease is twelve months. It starts on September 1, 2026 at noon and ends on August 31, 2027 at noon.",
 "If the Apartment is not ready on the start date because an earlier occupant has not left, the rent is not owed for the days the Tenant cannot move in. The end date stays the same.",
 "At the end of the term this Lease continues from month to month on the same terms unless either party has given the other written notice at least thirty days before the end date. This clause applies only to the end of the full term and not to leaving during it.",
 "A Tenant who stays after the Lease has ended without the Landlord's agreement owes a daily amount equal to one twentieth of the monthly rent for each day until the keys are returned.")
sec("Use of the Apartment",
 "The Apartment is to be used as a private home by the Tenant and the occupants named on the signature page. No other person may live there for more than fourteen nights in any three months without the Landlord's written consent.",
 "Working from home is allowed as long as it brings no regular visitors, no stored goods and no noise that can be heard outside the Apartment.",
 "Short-term letting of the Apartment or of any room in it, whether through a website or otherwise, is not allowed at any time.",
 "The Tenant may not use the Apartment for anything that raises the cost of insuring the Property, and must pay any increase in premium that such use causes.")
sec("Rent",
 "The rent is $1,650 a month. It is due on the first day of each month and may be paid through the resident portal, by bank transfer, or by check left at the office during opening hours.",
 "Rent for a part of a month is worked out by the day, using a month of thirty days.",
 "From March 1, 2027 the rent is $1,725 a month. The Landlord gives notice of this change by this clause, and no further notice will be sent.",
 "Rent received after the fifth day of the month carries a late charge of $60. A payment returned by the bank carries a charge of $35 in addition.",
 "Money received from the Tenant is applied first to charges, then to the oldest unpaid rent, and then to current rent.")
sec("Security deposit",
 "The Tenant pays a security deposit of $1,650 before receiving the keys. The deposit is held in a separate account and does not earn interest for the Tenant unless the law requires it.",
 "The Landlord may take from the deposit unpaid rent, the cost of repairing damage beyond ordinary wear, the cost of cleaning needed to return the Apartment to its condition on the start date, and the cost of replacing keys that are not returned.",
 "The Landlord returns what is left of the deposit within thirty days after the Tenant has moved out and given a forwarding address, with a written list of anything taken from it.",
 "The deposit is not rent. The Tenant may not use it to pay the last month's rent, nor may it be treated as payment of any other amount due under this Lease.")
sec("Utilities and services",
 "The Landlord pays for cold water, sewage, the collection of household waste, and the lighting and heating of the shared areas.",
 "The Tenant pays for electricity, internet and any other service used in the Apartment, and must open an account in the Tenant's own name within five days after the start date.",
 "An interruption of a service that the Landlord did not cause does not reduce the rent. If an interruption that the Landlord did cause lasts more than three days, the rent is reduced by the day until the service is restored.",
 "The Tenant must keep the Apartment heated to at least 55 degrees Fahrenheit from November 1 to March 31, including during absences, so that the pipes do not freeze.")
sec("Care, repairs and alterations",
 "The Tenant keeps the Apartment clean and tells the Landlord promptly, through the portal or in writing, about anything that is broken, leaking or unsafe.",
 "The Landlord starts urgent repairs within twenty-four hours after being told. Urgent repairs are those needed to restore heat between October and April, running water, electricity, or a door or window that no longer locks. Other repairs are started within ten working days.",
 "The Tenant pays for repairs made necessary by misuse or neglect by the Tenant, the Tenant's occupants or guests.",
 "The Tenant may hang pictures with nails or hooks made for that purpose. Painting, drilling into tile, changing locks, and fitting shelves that carry more than thirty pounds need the Landlord's written consent first.",
 "Improvements that cannot be removed without damage stay with the Apartment when the Tenant leaves, and the Landlord owes nothing for them.")
sec("Entry by the Landlord",
 "The Landlord may enter the Apartment to inspect it, make repairs, or show it to a possible buyer, lender or tenant, after giving at least twenty-four hours' notice and between 9 a.m. and 6 p.m.",
 "In an emergency, such as a fire, a burst pipe or the smell of gas, the Landlord may enter at any time without notice and must leave a note saying who entered and why.",
 "During the last forty-five days of the Lease the Landlord may show the Apartment up to three times a week.",
 "If the Tenant refuses entry that this Section allows, the Tenant pays the cost of any wasted visit.")
sec("Leaving before the end of the term",
 "The Tenant may end this Lease before the end of the term by giving written notice and paying a fee, as set out in this Section.",
 "The notice must reach the Landlord at least sixty days before the day on which the Tenant will move out. The day of moving out is not counted.",
 "The fee is two months' rent. It is due on the day the Tenant moves out and is separate from the rent owed up to that day.",
 "This Section applies to the whole Property except where an Addendum provides otherwise for a building.",
 "A Tenant who leaves without giving the notice required owes the rent for the notice period as well as the fee.",
 "The fee is not owed by a Tenant who must leave because of active military service or because the Apartment has been declared unfit to live in by a public authority.")
sec("Pets",
 "One cat or one dog weighing up to forty pounds when fully grown may be kept with the Landlord's written consent. Fish and small caged animals may be kept without consent.",
 "A non-refundable pet charge of $250 is due when consent is given, and pet rent of $25 a month is added to the rent from the following month.",
 "The Tenant removes the animal's waste from the shared areas at once and pays for any damage the animal causes.",
 "The Landlord may withdraw consent after two written complaints from other residents that turn out to be justified. An assistance animal is not a pet for the purposes of this Section.")
sec("Noise and conduct",
 "Quiet hours are from 10 p.m. to 7 a.m., and until 9 a.m. on Saturdays and Sundays.",
 "The Tenant is responsible for the behavior of occupants and guests anywhere on the Property.",
 "Smoking, including the use of electronic cigarettes, is not allowed in the Apartment, on balconies or in the shared areas. The Tenant pays for the removal of smoke residue.",
 "Barbecues that burn gas or charcoal may be used only at the grills beside the courtyard, and never on a balcony.")
sec("Shared areas",
 "The courtyard, laundry rooms, bicycle room and roof terrace are for residents and their guests. The Landlord may close any of them for maintenance.",
 "Laundry machines may be used from 7 a.m. to 10 p.m. Laundry left in a machine for more than an hour after the cycle ends may be placed in a basket by anyone who needs the machine.",
 "Bicycles are kept in the bicycle room or in the Apartment, not in hallways or on stairs. A bicycle without a current resident tag may be removed after fourteen days' notice posted in the room.",
 "Nothing may be stored in hallways, on stairs or in front of doors, because these are escape routes.")
sec("Insurance and liability",
 "The Tenant must keep renter's insurance with liability cover of at least $100,000 for the whole term, and must upload proof of it to the portal before receiving the keys.",
 "The Landlord's insurance does not cover the Tenant's belongings.",
 "The Landlord is liable for loss that the Landlord's own negligence causes. The Landlord is not liable for loss caused by other residents, by the weather, or by services supplied by others.",
 "If the Tenant's insurance lapses, the Landlord may buy cover for the Tenant's liability and charge its cost plus an administration charge of $15 a month.")
sec("Assignment and subletting",
 "The Tenant may not pass this Lease to another person or sublet the Apartment without the Landlord's written consent, which is not to be refused without a good reason.",
 "A request must name the proposed person and include the same documents that the Tenant gave when applying.",
 "The Landlord answers within fifteen days and may charge $150 for the work of considering the request.",
 "A Tenant who sublets stays responsible for the rent and for everything else in this Lease.")
sec("Damage to the Property",
 "If a fire, flood or similar event makes the Apartment unfit to live in, the rent stops on the day of the event and starts again when the Apartment has been repaired.",
 "If repairs will take more than sixty days, either party may end this Lease by written notice given within twenty days after the event. No fee is owed in that case.",
 "This Section does not apply where the Tenant, an occupant or a guest caused the event on purpose or through gross negligence.")
sec("Default",
 "The Tenant is in default if rent is more than ten days late, or if the Tenant breaks another term of this Lease and does not put it right within fourteen days after written notice.",
 "If the Tenant is in default the Landlord may end this Lease in the way the law allows and may recover the rent that falls due until the Apartment is let again.",
 "The Landlord must make a reasonable effort to let the Apartment again.",
 "Accepting late rent once does not mean that the Landlord accepts it in the future.")
sec("Notices",
 "A notice under this Lease must be in writing. It may be delivered by hand to the office, sent by certified mail, or sent through the message center of the resident portal.",
 "A notice sent through the portal arrives on the day it is sent. A notice sent by mail arrives on the third day after posting.",
 "Text messages and telephone calls are not notices.",
 "The Tenant must keep a current email address in the portal, and a notice sent to that address through the portal is good even if the Tenant does not read it.")
sec("Moving out",
 "On the last day the Tenant removes all belongings, returns every key, fob and access card, and leaves the Apartment as clean as it was on the start date.",
 "The Tenant may ask for a walk-through during the last ten days. The Landlord then lists what would be taken from the deposit, so that the Tenant can put it right.",
 "Belongings left behind are stored for fifteen days at the Tenant's cost and may then be disposed of.",
 "The freight elevator must be booked with the office at least five days before a move. Moves are allowed from 9 a.m. to 7 p.m.")
sec("General terms",
 "This Lease and its Addenda are the whole agreement. An Addendum that differs from a Section replaces that Section to the extent of the difference.",
 "If a court finds part of this Lease invalid, the rest stays in force.",
 "Changes to this Lease must be in writing and signed by both parties.",
 "The law of the state in which the Property stands governs this Lease.",
 "If more than one person signs as Tenant, each of them is responsible for the whole rent.")

ADD = ["""ADDENDUM A. FIXTURES AND APPLIANCES

A.1 The Apartment is let with a refrigerator, an electric range with oven, a range hood, a dishwasher, and window blinds in every room with a window.

A.2 The Landlord repairs or replaces these items when they fail through ordinary use. The Tenant replaces light bulbs, batteries in smoke alarms, and filters in the range hood.

A.3 The Tenant may replace an appliance with the Tenant's own only with written consent, and must store the original so that it can be put back.

A.4 The refrigerator water filter is replaced by the Landlord each spring. The Tenant is told the date a week in advance.""",
"""ADDENDUM B. RULES FOR THE ROOF TERRACE

B.1 The roof terrace is open from 8 a.m. to 10 p.m. from April to October.

B.2 Groups of more than eight people need a reservation, which the office gives free of charge for up to three hours.

B.3 Glass containers, amplified music and open flames are not allowed on the roof terrace.

B.4 The Landlord may close the terrace at short notice in high winds.""",
"""ADDENDUM C. TERMS FOR BUILDING B

C.1 Building B was renovated in 2025 with the help of a city loan, and the terms of that loan require the following changes for apartments in Building B.

C.2 The elevator in Building B is out of service for inspection on the first Tuesday of February and August.

C.3 In Section 9.2, "sixty days" is replaced by "ninety days".

C.4 In Section 9.3, "two months' rent" is replaced by "one month's rent, at the rate in force on the day the Tenant moves out".

C.5 Window air conditioners may not be fitted in Building B, because each apartment has its own cooling unit.

C.6 The hallways of Building B have motion-sensing lights. The Tenant must not cover the sensors.""",
"""ADDENDUM D. PACKAGES AND DELIVERIES

D.1 Packages are left in the lockers beside the mail room. The resident portal sends a code when a package arrives.

D.2 A package left in a locker for more than five days is moved to the office. After thirty days it is returned to the sender.

D.3 The Landlord is not responsible for packages left outside the lockers by a carrier.

D.4 Food deliveries are met at the front door of the building. Codes for the front door may not be given to delivery services.""",
"""ADDENDUM E. WASTE AND RECYCLING

E.1 Household waste goes in closed bags into the bins in the yard behind Building C. Cardboard is flattened first.

E.2 Furniture, mattresses and electronics are not household waste. The office arranges collection for $40 an item.

E.3 Paint, oil and batteries are taken to the city collection point by the Tenant.

E.4 A resident who leaves waste beside the bins pays $50 for each time."""]

# The house rules make up the bulk of a real lease's page count. They are plain, varied and never touch notice, fees for leaving, or rent.
ROOMS = [("kitchen", "the range hood filter", "grease", "month"), ("bathroom", "the extractor fan cover", "dust", "two months"), ("laundry room", "the lint trap", "lint", "use"),
         ("bedroom", "the window tracks", "grit", "season"), ("living room", "the radiator fins", "dust", "season"), ("entry", "the door seal", "grit", "season"), ("balcony", "the drain", "leaves", "month"), ("closet", "the sliding rail", "dust", "season")]
def rules():
    out = ["ADDENDUM F. CARE GUIDE FOR RESIDENTS\n\nThis guide explains how to look after an apartment at Harbor Row. It forms part of the Lease."]
    n = 1
    for room, part, dirt, every in ROOMS:
        P = [f"In the {room}, clean {part} once every {every}. A build-up of {dirt} is the most common cause of a service call in this room.",
             f"Use a mild cleaner in the {room}. Products that contain bleach or acid can discolor the surfaces, and the repair is charged to the resident.",
             f"If something in the {room} leaks, drips or smells of burning, stop using it and report it through the portal with a photograph. Do not try to open or repair it.",
             f"Air out the {room} for ten minutes a day in cold weather, with the window fully open instead of tilted. This keeps moisture down and costs less heat than a window left ajar.",
             f"Mold in the {room} smaller than a hand can be wiped away with a mild cleaner. Report anything larger on the day it is found, so that the cause can be looked for.",
             f"Furniture in the {room} should stand at least two inches from outside walls, so that air can move behind it.",
             f"Before a holiday, check the {room} once more: windows closed, taps off, and nothing left switched on that does not need to be.",
             f"When the Tenant moves in, the condition of the {room} is recorded with photographs, and both parties keep a copy. The same list is used when the Tenant moves out."]
        out.append("\n\n".join(f"F.{n+i} {p}" for i, p in enumerate(P))); n += len(P)
    return "\n\n".join(out)

def text():
    head = "HARBOR ROW RESIDENCES\nRESIDENTIAL LEASE AGREEMENT"
    sig = "SIGNATURES\n\nApartment: B-14\nTenant: ______________________    Date: ____________\nLandlord, for Harbor Row Residences: ______________________    Date: ____________"
    return "\n\n\n".join([head, *S, *ADD, rules(), sig]) + "\n"

def pages(t, width=78, lines=36):
    """Page count at 78 columns and 36 lines, a double-spaced letter page."""
    L = [w for l in t.split("\n") for w in (textwrap.wrap(l, width) or [""])]
    return -(-len(L) // lines), L

if __name__ == "__main__":
    t = text(); pathlib.Path(__file__).with_name("lease.txt").write_text(t)
    n, L = pages(t)
    where = {k: next(i for i, l in enumerate(L) if k in l) // 36 + 1 for k in ("9.2 ", "9.3 ", "4.3 ", "C.3 ", "C.4 ")}
    print(len(t.split()), "words", n, "pages", where)
