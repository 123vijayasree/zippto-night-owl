import re
from docx import Document
from docx.shared import Pt, Inches
from run import build

d = Document()
for s in d.sections:
    s.page_width, s.page_height = Inches(8.27), Inches(11.69)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(0.8)
d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(11)
H = lambda t: d.add_heading(t, 2)
P = d.add_paragraph
B = lambda t: d.add_paragraph(t, style="List Bullet")

d.add_heading("Memo to the CFO: Night delivery", 1)
P("Data: 28 September to 22 November 2026 (8 weeks), 4 cities.")
H("Recommendation")
P("Keep night delivery only as a fixed-term test. Stop free delivery now, and try two night stores instead of four in Hyderabad and Gurugram.")
H("What the data says")
B("Each night order loses ₹21.52; each day order earns ₹97.17. Before store cost a night order earns ₹48.71, but ₹2,300 per store per night wipes it out.")
B("Night orders are 16.89% of all orders. Their value is lower (₹475 vs ₹575) and refunds higher (2.72% vs 1.81%). On-time delivery is better (80.31% vs 66.58%).")
B("Margin per night order by city: Hyderabad ₹-52.14, Gurugram ₹-50.65, Mumbai ₹-9.41, Bengaluru ₹-1.77.")
H("Is it building a habit?")
P("85.72% of night customers ordered at night twice or more. That alone does not prove that night delivery creates new demand. Free delivery raised night orders per user by 14.85%, but the lift fell from about 38% in week 1 to about 1% in week 8. It also cut margin per assigned user, before store cost, from ₹40.30 to ₹27.82.")
H("Expected effect (estimate)")
P("With the fee charged to everyone, at the control group's order rate, the loss is about ₹13.5 per night order. With two night stores in Hyderabad and Gurugram as well, it could become a profit of about ₹5 per order, only if those cities keep all their night demand. This is untested.")
H("Next step")
P("Run the change for 4 weeks. Track margin per night order, night orders per store and on-time %. Close night delivery in any city still losing money at the end.")

d.add_page_break()
d.add_heading("Method and the 12 answers", 1)
P("Cleaning: one row per order_id (3,702 duplicates removed), test orders dropped, city spellings merged, UTC timestamps (102,224 raw rows) converted to IST, refunds linked to the original order. Only delivered orders are analysed.")
P("Assumptions: margin follows the cost sheet, so refunds are not deducted (deducting 22% of refunded GMV gives about ₹-24 night and ₹95 day). Store cost covers 16 night stores for 56 nights.")
c = build()
for block in re.split(r"(?m)^(?=-- Q)", open("02_questions.sql").read()):
    if not block.strip(): continue
    title, sql = block.split("\n", 1)
    d.add_heading(title[3:], 3)
    df = c.execute(sql).df()
    t = d.add_table(rows=1, cols=len(df.columns)); t.style = "Light Grid Accent 1"
    for i, col in enumerate(df.columns): t.rows[0].cells[i].text = col
    for row in df.itertuples(index=False):
        for cell, v in zip(t.add_row().cells, row):
            cell.text = f"{v:,.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    r = P().add_run(sql.strip()); r.font.name = "Consolas"; r.font.size = Pt(8)
d.save("Zippto_Night_Owl_Report.docx")
