from fpdf import FPDF
import os

class HindiGuidePDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font('DejaVu', '', '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf', uni=True)
        self.add_font('DejaVu', 'B', '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', uni=True)
        self.add_font('DejaVu', 'I', '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Oblique.ttf', uni=True)
        self.add_font('DejaVu', 'BI', '/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-BoldOblique.ttf', uni=True)
    
    def header(self):
        if self.page_no() > 1:
            self.set_font('DejaVu', 'I', 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 5, 'Local Business Meta + Google Ads Complete Guide (Hinglish)', align='C')
            self.ln(8)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')
    
    def chapter_title(self, title):
        self.set_font('DejaVu', 'B', 14)
        self.set_text_color(0, 70, 130)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(0, 70, 130)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)
    
    def section_title(self, title):
        self.set_font('DejaVu', 'B', 11)
        self.set_text_color(40, 40, 40)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)
    
    def body_text(self, text):
        self.set_font('DejaVu', '', 9.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5, text)
        self.ln(2)
    
    def bullet_point(self, text, indent=10):
        x = self.get_x()
        self.set_font('DejaVu', '', 9.5)
        self.set_text_color(30, 30, 30)
        self.cell(indent, 5, '•')
        self.multi_cell(0, 5, text)
        self.ln(1)
    
    def bold_bullet(self, bold_part, normal_part, indent=10):
        x = self.get_x()
        self.set_font('DejaVu', '', 9.5)
        self.set_text_color(30, 30, 30)
        self.cell(indent, 5, '•')
        self.set_font('DejaVu', 'B', 9.5)
        self.write(5, bold_part)
        self.set_font('DejaVu', '', 9.5)
        self.write(5, normal_part)
        self.ln(6)
    
    def checklist_item(self, text, done=False):
        self.set_font('DejaVu', '', 9.5)
        self.set_text_color(30, 30, 30)
        checkbox = '☑' if done else '☐'
        self.cell(10, 5, checkbox)
        self.multi_cell(0, 5, text)
        self.ln(1)
    
    def table_row(self, cells, widths, bold=False, header=False, fill=False):
        if header:
            self.set_font('DejaVu', 'B', 8.5)
            self.set_fill_color(0, 70, 130)
            self.set_text_color(255, 255, 255)
        elif bold:
            self.set_font('DejaVu', 'B', 8.5)
            self.set_text_color(30, 30, 30)
            self.set_fill_color(240, 245, 250)
        else:
            self.set_font('DejaVu', '', 8.5)
            self.set_text_color(30, 30, 30)
            if fill:
                self.set_fill_color(248, 248, 248)
            else:
                self.set_fill_color(255, 255, 255)
        
        max_h = 5
        for i, (cell, w) in enumerate(zip(cells, widths)):
            self.cell(w, max_h, cell, border=1, fill=True, align='L' if i == 0 else 'C')
        self.ln(max_h)


pdf = HindiGuidePDF()
pdf.alias_nb_pages()
pdf.set_auto_page_break(auto=True, margin=20)
pdf.add_page()

# ===== COVER PAGE =====
pdf.ln(30)
pdf.set_font('DejaVu', 'B', 28)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 15, 'Local Business Digital Ads', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 15, 'Complete Beginner\'s Guide', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)
pdf.set_font('DejaVu', '', 16)
pdf.set_text_color(80, 80, 80)
pdf.cell(0, 10, 'Meta (Facebook/Instagram) + Google Ads', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(3)
pdf.set_font('DejaVu', 'I', 13)
pdf.set_text_color(100, 100, 100)
pdf.cell(0, 10, 'Step-by-Step | Hinglish | Examples | Checklists', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(15)
pdf.set_draw_color(0, 70, 130)
pdf.set_line_width(0.5)
pdf.line(60, pdf.get_y(), 150, pdf.get_y())
pdf.ln(10)
pdf.set_font('DejaVu', '', 11)
pdf.set_text_color(60, 60, 60)
pdf.cell(0, 8, 'Target: Kirana, Clothing, Coaching, Restaurant, Salon,', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 8, 'Gym, Real Estate, Clinic, Home Services, Cloud Kitchen', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(10)
pdf.set_font('DejaVu', 'B', 11)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 8, 'Budget to Start: Rs 15,000 - 25,000 / month (Rs 500-800/day)', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(20)
pdf.set_font('DejaVu', 'I', 9)
pdf.set_text_color(128, 128, 128)
pdf.cell(0, 6, 'Generated for Indian Local Business Owners', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 6, 'Version 1.0 | 2024', align='C', new_x="LMARGIN", new_y="NEXT")

# ===== TABLE OF CONTENTS =====
pdf.add_page()
pdf.chapter_title('Table of Contents')
toc_items = [
    ('Phase 1: Foundation (Week 1)', '3'),
    ('  1.1 Meta Business Manager Setup', '3'),
    ('  1.2 Meta Pixel + CAPI (Critical)', '4'),
    ('  1.3 Google Ads + GA4 + GTM Triple Setup', '5'),
    ('  1.4 Domain Verification & Brand Safety', '6'),
    ('  Phase 1 Completion Checklist', '6'),
    ('Phase 2: Meta Ads - Lead Gen + Sales (Week 2-3)', '7'),
    ('  2.1 Campaign Objectives (Only 2)', '7'),
    ('  2.2 Account Structure', '7'),
    ('  2.3 Targeting Strategy 2024', '8'),
    ('  2.4 Location Targeting for Local Business', '8'),
    ('  2.5 Creative Framework (Hook-Value-Proof-CTA)', '9'),
    ('  2.6 Creative Formats & Specs', '9'),
    ('  2.7 Instant Form Setup (High Conversion)', '10'),
    ('  2.8 Budget & Bidding Strategy', '10'),
    ('  2.9 Weekly Routine (Mon/Fri)', '11'),
    ('  Phase 2 Completion Checklist', '11'),
    ('Phase 3: Google Ads - High Intent Capture (Week 4)', '12'),
    ('  3.1 Campaign Types (Only 3)', '12'),
    ('  3.2 Search Campaign Structure (SKAG Light)', '12'),
    ('  3.3 RSA - 15 Headlines / 4 Descriptions Formula', '13'),
    ('  3.4 Bidding Strategy Progression', '14'),
    ('  3.5 Performance Max (PMax) with Guardrails', '14'),
    ('  3.6 Local Services Ads (LSA) - Game Changer', '15'),
    ('  3.7 Weekly Routine', '15'),
    ('  Phase 3 Completion Checklist', '16'),
    ('Phase 4: Optimization & Scale (Month 2+)', '17'),
    ('  4.1 Meta Optimization Playbook', '17'),
    ('  4.2 Google Optimization Playbook', '18'),
    ('  4.3 Attribution & Reporting Dashboard', '18'),
    ('  4.4 Advanced Tactics (Month 3+)', '19'),
    ('90-Day Roadmap Summary', '19'),
    ('Tools & Resources (Free/Low-Cost Stack)', '20'),
    ('Top 10 Mistakes Beginners Make', '20'),
    ('Final Master Checklist (Print & Pin)', '21'),
]
for item, page in toc_items:
    pdf.set_font('DejaVu', 'B' if not item.startswith('  ') else '', 10)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(160, 6, item.strip())
    pdf.set_font('DejaVu', '', 10)
    pdf.cell(20, 6, page, align='R')
    pdf.ln(6)

# ===== PHASE 1 =====
pdf.add_page()
pdf.chapter_title('Phase 1: Foundation (Week 1)')
pdf.body_text('Yeh sabse important phase hai. 80% log yahan galti karte hain aur baad mein CPL high aata hai, account ban hota hai, ya data track nahi hota. Is phase ko skip mat karna.')

pdf.section_title('1.1 Meta Business Manager Banayein - Personal Profile se mat chalayein')
pdf.body_text('Personal Facebook profile se ads chalana risk hai: account ban ho sakta hai, business assets (pixel, catalog, audience) aapke nahi honge, support nahi milega, team add nahi kar sakte.')

pdf.bold_bullet('Step: ', 'business.facebook.com -> Create Account')
pdf.bullet_point('Business Name: Apna business naam (jaise: "Sharma Cloth Store")')
pdf.bullet_point('Business Email: biz@domain.com ya name.business@gmail.com (personal email mat do)')
pdf.bullet_point('Time Zone: Asia/Kolkata | Currency: INR')
pdf.bullet_point('2-Factor Authentication ON karein (Security -> Two-Factor) - MANDATORY')
pdf.bullet_point('Backup Admin jodein - bhai/partner/vishwasniya karyakarta ko (aapka account band ho to wo chala sake)')
pdf.body_text('Pro Tip: Agar pehle se Personal Ad Account hai, use Business Manager me "Add/Request Access" karein - naya na banayein. History/Pixel data bachega.')

pdf.section_title('1.2 Meta Pixel (ab Dataset kehlata hai) - Sabse Critical Step')
pdf.body_text('Bina Pixel ke Meta ko pata nahi chalta kaun website aaya, kaun form bhara, kaun kharida. Algorithm seekh nahi pata. CAPI (Conversions API) 2024 se mandatory hai - iOS 14.5+ ke baad 40-60% events lost hote hain bina CAPI ke.')

pdf.bold_bullet('Setup: ', 'Events Manager -> Connect Data Sources -> Web -> Meta Pixel')
pdf.bullet_point('Pixel Name: BusinessName_Website (e.g., SharmaCloth_Website)')
pdf.bullet_point('Automatic Advanced Matching ON karein (Settings -> Event Setup)')
pdf.bullet_point('Conversions API (CAPI) Enable karein - YEH MANDATORY HAI')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'CAPI Setup by Platform:', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('WordPress: "PixelYourSite" ya "WPCode" plugin se (Free)')
pdf.bullet_point('Shopify: Online Store -> Preferences -> Meta Pixel ID daalein + CAPI Auto-on')
pdf.bullet_point('Custom Site: Developer se bolo Server-side Events bhejne ke liye')

pdf.body_text('Test karein: Events Manager -> Test Events -> Apni website kholein -> PageView, ViewContent, AddToCart, InitiateCheckout, Purchase - sab Green hone chahiye.')

pdf.section_title('1.3 Google Ads Account + GA4 + GTM - Triple Setup')
pdf.body_text('Teenon ka alag-alag kaam hai. Google Ads = Ads chalane ke liye. GA4 = Analytics/Tracking. GTM = Tags manage karne ke bina developer ke.')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.cell(0, 6, 'Step A: Google Ads Account', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('ads.google.com -> Start Now -> Expert Mode (Smart Campaign MAT CHUNNA!)')
pdf.bullet_point('Create Account without Campaign')
pdf.bullet_point('Billing: India, INR, Time Zone: Kolkata')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.cell(0, 6, 'Step B: Google Analytics 4 (GA4)', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('analytics.google.com -> Start Measuring')
pdf.bullet_point('Property: BusinessName_Website')
pdf.bullet_point('Data Stream: Web -> Enhanced Measurement ON (Scroll, Video, File Download, Form Submit)')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.cell(0, 6, 'Step C: Google Tag Manager (GTM) - Yeh sabse Pro tarika hai', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('tagmanager.google.com -> Create Account -> Container: Web -> GTM-XXXXXX code milega')
pdf.bullet_point('GTM me ye 3 Tags banayein (bina developer ke):')

# GTM Tags Table
widths = [35, 35, 50, 60]
pdf.table_row(['Tag Name', 'Type', 'Trigger', 'Purpose'], widths, header=True)
pdf.table_row(['GA4 - Config', 'GA4 Configuration', 'All Pages', 'Pageviews + Enhanced Measurement'], widths)
pdf.table_row(['GA4 - Phone Click', 'GA4 Event', 'Click - Just Links - tel:', 'Call Button Clicks Track honge'], widths, fill=True)
pdf.table_row(['GA4 - WhatsApp Click', 'GA4 Event', 'Click - Just Links - wa.me/api.whatsapp.com', 'WhatsApp Clicks Track honge'], widths)
pdf.ln(3)

pdf.body_text('GTM Preview Mode se Test karein -> Publish -> Version Name: "Initial Setup - Date"')
pdf.body_text('Link Everything: Google Ads -> Tools -> Linked Accounts -> GA4 Link karein. Google Ads -> Tools -> Conversions -> Import from GA4 -> phone_click, whatsapp_click, form_submit Import karein.')

pdf.section_title('1.4 Domain Verification & Brand Safety - Account Ban se bachne ke liye')
pdf.bullet_point('Meta: Business Settings -> Brand Safety -> Domains -> Add Domain -> DNS TXT Record ya Meta Tag <head> me lagayein')
pdf.bullet_point('Verified Domain se: Link Ads chalte hain, Trust Score badhta hai, Ban Risk kam')
pdf.bullet_point('Google Ads: Tools -> Setup -> Brand Guidelines -> Logo, Business Name, Colors Set karein')

pdf.section_title('Phase 1 Completion Checklist - Sab Green to Phase 2 shuru karein')
items = [
    'Business Manager + 2FA + Backup Admin',
    'Pixel + CAPI (Test Events Green) - Events Manager me check karein',
    'Google Ads Expert Mode Account (Smart Campaign nahi)',
    'GA4 + Enhanced Measurement (Real-time report me khud visit karke dekhein)',
    'GTM Container + 3 Tags Published (Preview Mode me test karein)',
    'Ads <-> GA4 Linked + Conversions Imported (24-48hr lag sakte hain)',
    'Domain Verified (Meta + Google)'
]
for item in items:
    pdf.checklist_item(item)

# ===== PHASE 2 =====
pdf.add_page()
pdf.chapter_title('Phase 2: Meta Ads - Lead Gen + Sales (Week 2-3)')

pdf.section_title('2.1 Campaign Objective - Sirf 2 Choose karein Beginners ke liye')
pdf.body_text('Meta pe 10+ objectives hain, lekin beginners ke liye sirf 2 kaam ke hain:')

widths = [55, 55, 70]
pdf.table_row(['Business Type', 'Objective', 'Why'], widths, header=True)
pdf.table_row(['Services/High-Ticket\n(Coaching, Real Estate,\nClinic, B2B)', 'Leads\n(Instant Forms)', 'Form FB/Insta pe hi khulta hai,\nDrop-off kam'], widths)
pdf.table_row(['Walk-in/Retail/Low-Ticket\n(Clothes, Restaurant,\nSalon, Kirana)', 'Sales\n(Website/Shop Visits)', 'Website/Map par bhejo,\nPixel Data milega'], widths)
pdf.ln(3)
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'AVOID: Traffic, Engagement, Video Views, Awareness - ye Branding ke liye hain, Direct Response nahi dete', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)

pdf.section_title('2.2 Account Structure - Golden Rule: 1 Campaign = 1 Objective = 1 Geo')
pdf.body_text('Structure: Campaign -> Ad Set -> Ad')
pdf.set_font('DejaVu', 'B', 9)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'Example - Coaching Class (JEE/NEET) in Indore:', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9)
pdf.bullet_point('Campaign: Indore_Leads_JEE_NEET')
pdf.bullet_point('  Ad Set 1: Parents_35-50_AllPlacements (Broad + Parents Interest)')
pdf.bullet_point('  Ad Set 2: Students_16-20_AllPlacements (Broad + JEE/NEET Interest)')
pdf.bullet_point('  Ad Set 3: Retarget_WebsiteVisitors_180d (Custom Audience)')
pdf.bullet_point('  Ad Set 4: Lookalike_Leads_1% (baad me banega)')
pdf.bullet_point('  Each Ad Set -> 3-4 Ads (Video, Carousel, Single Image, UGC)')

pdf.section_title('2.3 Targeting Strategy - 2024 me Broad > Interest')
pdf.body_text('Meta ka Algorithm ab khud Best Audience dhundhta hai. Interest daalne se audience chhoti hoti hai, CPM badhta hai, Learning Phase lamba khinchta hai.')

widths = [35, 65, 40]
pdf.table_row(['Stage', 'Targeting', 'Budget Split'], widths, header=True)
pdf.table_row(['Week 1-2 (Learning)', 'Broad (Location Only, Age 18-55)', '60%'], widths)
pdf.table_row(['Week 2-3', 'Broad + 1-2 Interests (Parents, Education, Competitors)', '30%'], widths, fill=True)
pdf.table_row(['Week 3+', 'Retargeting (Website Visitors, Video Watchers, Form Openers)', '10%'], widths)
pdf.ln(3)
pdf.body_text('Exception: Bahut Niche B2B (jaise: "Industrial Pump Manufacturers") - wahan Interest/Job Title zaroori.')

pdf.section_title('2.4 Location Targeting - Local Business ke liye Critical')
pdf.bullet_point('Ad Set -> Locations -> "People living in or recently in this location"')
pdf.bullet_point('Radius Targeting: Business Address se 5km, 10km, 15km (Test karein)')
pdf.bullet_point('Exclude: Industrial Areas, Slums, Competitor Locations (agar pata ho)')
pdf.bullet_point('Pin Code Level: Agar Specific Areas pata hain (Posh Colonies, Student Areas)')
pdf.body_text('Pro Tip: 5km Radius se shuru karein -> CPL dekhein -> Expand to 10km -> fir 15km. Metro Cities: 3-5km kaafi hota hai. Tier 2/3: 10-15km tak jayein.')

pdf.section_title('2.5 Creative Framework - Hook -> Value -> Proof -> CTA')
pdf.body_text('Har Ad me 4 Elements hone chahiye:')

widths = [30, 55, 95]
pdf.table_row(['Element', 'What to Show', 'Example (Coaching)'], widths, header=True)
pdf.table_row(['Hook (0-3s)', 'Pain Point / Desire / Curiosity', 'Aapka bachcha 12vi me 85% laya lekin JEE me 90 percentile nahi aaya?'], widths)
pdf.table_row(['Value (3-15s)', 'Solution / Method / USP', 'Hamara 6-Month Crash Course: 92% Students 95+ Percentile'], widths, fill=True)
pdf.table_row(['Proof (15-25s)', 'Results / Testimonial / Demo', 'Rohit Sharma - 99.2 %ile, AIIMS Delhi - Parent Video'], widths)
pdf.table_row(['CTA (Last 3s)', 'Clear Action', 'Neeche Form bharein -> Free Demo Class Book karein'], widths, fill=True)
pdf.ln(3)

pdf.section_title('2.6 Creative Formats - Test All 4, Winner ko Scale karein')
widths = [35, 40, 50, 55]
pdf.table_row(['Format', 'Best For', 'Specs', 'Production Cost'], widths, header=True)
pdf.table_row(['Short Video\n(Reels/Stories)', 'High Engagement,\nLow CPL', '9:16, 15-30s,\nCaptions Mandatory', 'Rs 0 (Phone) -\nRs 5k (Editor)'], widths)
pdf.table_row(['Carousel', 'Multiple Products/USPs', '2-10 Cards,\n1:1 or 4:5', 'Rs 0 (Canva)'], widths, fill=True)
pdf.table_row(['Single Image\n+ Long Copy', 'Older Audience (35+),\nHigh-Ticket', '1:1 or 4:5,\nHeadline + Primary Text', 'Rs 0'], widths)
pdf.table_row(['UGC / Customer\nVideo', 'Trust Building,\nSocial Proof', '9:16, Raw/Unpolished', 'Rs 500-2000/\nCustomer'], widths, fill=True)
pdf.ln(3)
pdf.body_text('Budget-Friendly Start: Canva Pro (Rs 4000/yr) + Phone Camera + CapCut (Free) = Professional Creatives ban jayenge. Don\'t Overthink: Raw, Authentic > Polished, Corporate - Local Business me Trust Raw se banta hai.')

pdf.section_title('2.7 Instant Form Setup (Lead Gen Objective) - High Conversion ke liye')
pdf.bullet_point('Ads Manager -> Tools -> Instant Forms -> Create Form')
pdf.body_text('Form Structure (Minimal Fields = Higher Conversion):')

widths = [40, 25, 115]
pdf.table_row(['Field', 'Required?', 'Tips'], widths, header=True)
pdf.table_row(['Full Name', 'Yes', ''], widths)
pdf.table_row(['Phone Number', 'Yes', 'WhatsApp Number hi maangein - "WhatsApp par jankari bhejenge" likhein'], widths, fill=True)
pdf.table_row(['City/Area', 'Yes', 'Dropdown me apne Service Areas daalein'], widths)
pdf.table_row(['Requirement/Interest', 'Optional', 'Checkboxes: "JEE Crash Course", "NEET Test Series", "Foundation Batch"'], widths)
pdf.table_row(['Preferred Time', 'Optional', '"Morning", "Evening", "Weekend"'], widths, fill=True)
pdf.table_row(['Custom Disclaimer', 'Yes', '"We\'ll call/WhatsApp within 30 mins. No Spam."'], widths)
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 6, 'Thank You Screen:', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('"Dhanyawad! Hamari Team 30 minute me WhatsApp/Call karegi"')
pdf.bullet_point('Button: "WhatsApp par Chat karein" -> https://wa.me/91XXXXXXXXXX?text=Hi%2C%20I%20filled%20the%20form%20for%20JEE%20Course')
pdf.ln(2)
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'Speed to Lead = Conversion: Form bharne ke 5 MINUTE ke andar Call/WhatsApp karein - 1 ghante baad Conversion 60% gir jati hai', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)

pdf.section_title('2.8 Budget & Bidding - Shuruat me Manual, fir Advantage+')
widths = [35, 40, 50, 55]
pdf.table_row(['Phase', 'Daily Budget', 'Bid Strategy', 'Duration'], widths, header=True)
pdf.table_row(['Learning (Week 1-2)', 'Rs 500-800/Ad Set', 'Cost Per Result Goal\n(CPL Target daalein)', '7-14 Days'], widths)
pdf.table_row(['Optimization (Wk 3-4)', 'Winner Ad Sets x 1.5x', 'Cost Per Result Goal\n(Adjusted)', 'Ongoing'], widths, fill=True)
pdf.table_row(['Scale (Month 2+)', 'Rs 2000+/Ad Set', 'Advantage+ Campaign\nBudget (CBO)', 'When Stable'], widths)
pdf.ln(3)

pdf.body_text('CPL Targets (Indicative - apne Area/Category ke hisaab se Adjust karein):')
widths = [50, 35, 35, 35]
pdf.table_row(['Category', 'Good CPL', 'Great CPL', 'Too High'], widths, header=True)
pdf.table_row(['Coaching/Edutech', 'Rs 150-300', 'Rs 80-150', 'Rs 400+'], widths)
pdf.table_row(['Real Estate (Broker)', 'Rs 300-600', 'Rs 150-300', 'Rs 800+'], widths, fill=True)
pdf.table_row(['Clinic/Dentist', 'Rs 200-400', 'Rs 100-200', 'Rs 500+'], widths)
pdf.table_row(['Restaurant/Cloud Kitchen', 'Rs 50-150', 'Rs 30-80', 'Rs 200+'], widths, fill=True)
pdf.table_row(['Salon/Spa', 'Rs 80-200', 'Rs 50-100', 'Rs 300+'], widths)
pdf.table_row(['Home Services', 'Rs 100-250', 'Rs 60-120', 'Rs 350+'], widths, fill=True)
pdf.ln(3)
pdf.body_text('Cost Per Result Goal daalne se Meta aapka CPL control rakhta hai - lekin bahut kam mat daalein (Learning Phase me Algorithm kharcha karta hai data jutane me).')

pdf.section_title('2.9 Phase 2 Weekly Routine - Monday 30 Min, Friday 1 Hour')
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'Monday (30 Min):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Weekend ka Data Check: CPL, Lead Quality, Spend')
pdf.bullet_point('High CPL Ad Sets -> Pause ya Budget -20%')
pdf.bullet_point('Low CPL Ad Sets -> Budget +20-30%')
pdf.bullet_point('Creative Fatigue Check: Frequency > 2.5 -> New Creative daalein')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'Friday (1 Hour):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Weekly Lead Quality Audit: Sales Team se puchen - "Kitne Qualified the?"')
pdf.bullet_point('Bad Leads ke Patterns dhundhein (Wrong Area, Wrong Budget, Just Curious)')
pdf.bullet_point('Negative Audience banayein: Bad Lead Phone Numbers -> Customer List -> Exclude')
pdf.bullet_point('New Creative Concepts: 2-3 Fresh Hooks Test karein')
pdf.bullet_point('Budget Reallocation: Best Performing Campaign/Ad Set ko zyada dein')

pdf.section_title('Phase 2 Completion Checklist')
items = [
    '1 Campaign per Objective + Geo',
    '3-4 Ad Sets per Campaign (Broad, Interest, Retarget)',
    '3-4 Ads per Ad Set (Video, Carousel, Image, UGC)',
    'Instant Form + Thank You Screen + WhatsApp Button',
    'CPL Target Set (Realistic for Category)',
    'Weekly Routine Started (Mon/Fri)',
    'CPL <= Target for 7 Consecutive Days -> Phase 3 Ready'
]
for item in items:
    pdf.checklist_item(item)

# ===== PHASE 3 =====
pdf.add_page()
pdf.chapter_title('Phase 3: Google Ads - High Intent Capture (Week 4)')
pdf.body_text('Philosophy: Meta = Demand Generation (logo ko pata nahi tha, aapne jagaya). Google = Demand Capture (log pehle se dhundh rahe hain, aap samne aao).')

pdf.section_title('3.1 Campaign Types - Sirf 3 Chalayein Beginners ke liye')
widths = [40, 60, 40]
pdf.table_row(['Campaign', 'When to Use', 'Intent Level'], widths, header=True)
pdf.table_row(['Search', '"Best JEE Coaching Indore",\n"Dentist Near Me"', 'Highest'], widths)
pdf.table_row(['Performance Max (PMax)', 'Multiple Goals, Limited\nTime/Expertise', 'High (Automated)'], widths, fill=True)
pdf.table_row(['Local Services Ads (LSA)', 'Plumber, Electrician,\nAC Repair, Locksmith', 'Highest + Trust Badge'], widths)
pdf.ln(3)
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'AVOID Initially: Display, Video (YouTube), Discovery, Demand Gen - ye Retargeting/Branding ke liye hain', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)

pdf.section_title('3.2 Search Campaign Structure - SKAG (Single Keyword Ad Group) Light Version')
pdf.body_text('Campaign: Search_Indore_JEE_Coaching')
pdf.bullet_point('Ad Group 1: [JEE Coaching Indore] - Exact + Phrase Match')
pdf.bullet_point('Ad Group 2: [NEET Coaching Indore] - Exact + Phrase Match')
pdf.bullet_point('Ad Group 3: [Best Coaching Indore] - Phrase Match')
pdf.bullet_point('Ad Group 4: [JEE Crash Course Indore] - Exact Match')
pdf.bullet_point('Each Ad Group -> 3 Responsive Search Ads (RSAs)')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.cell(0, 6, 'Keyword Match Types - 2024 Strategy:', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('DejaVu', '', 9.5)
widths = [30, 30, 55, 35]
pdf.table_row(['Match Type', 'Syntax', 'Use For', 'Control'], widths, header=True)
pdf.table_row(['Exact', '[keyword]', 'High Intent, High Volume\nCore Terms', 'Maximum'], widths)
pdf.table_row(['Phrase', '"keyword"', 'Medium Intent,\nVariations Capture', 'Medium'], widths, fill=True)
pdf.table_row(['Broad', 'keyword', 'AVOID (Smart Bidding ke\nsaath bhi risky)', 'Minimum'], widths)
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'Negative Keywords - DAILY ADD KAREIN (Search Terms Report se):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9)
pdf.body_text('free, jobs, vacancy, salary, course fee, syllabus, books, pdf, download, youtube, review, complaint, scam, cheap, low cost, part time, online only, distance learning')

pdf.section_title('3.3 RSA (Responsive Search Ads) - 15 Headlines, 4 Descriptions Formula')
pdf.body_text('Headlines (15 me se Google 3 dikhata hai):')

widths = [25, 55, 100]
pdf.table_row(['Slot', 'Formula', 'Example'], widths, header=True)
pdf.table_row(['H1-H3', 'Primary Keyword + Location', 'JEE Coaching Indore, NEET Classes Indore, Best Coaching in Indore'], widths)
pdf.table_row(['H4-H6', 'USP / Differentiator', '92% Students 95+ %ile, 6 Month Crash Course, IITian Faculty'], widths, fill=True)
pdf.table_row(['H7-H9', 'Offer / Urgency', 'Free Demo Class Today, Limited Seats - Batch Starts Monday, Early Bird 20% Off'], widths)
pdf.table_row(['H10-H12', 'Trust / Social Proof', '500+ IIT Selections, 15 Years Experience, Google 4.9 Rating'], widths, fill=True)
pdf.table_row(['H13-H15', 'CTA / Action', 'Book Free Demo Now, Call 9XXXXXXXXX, WhatsApp for Details'], widths)
pdf.ln(3)

pdf.body_text('Descriptions (4 me se 2 dikhte hain):')
pdf.table_row(['Slot', 'Formula', 'Example'], widths, header=True)
pdf.table_row(['D1', 'Problem + Solution + Proof', 'Struggling with JEE Prep? Our 6-Month Crash Course helped 92% Students score 95+ Percentile. IITian Faculty.'], widths)
pdf.table_row(['D2', 'Offer + Low Risk + CTA', 'Free Demo Class This Week. No Obligation. Limited Seats. Call or WhatsApp 9XXXXXXXXX to Book.'], widths, fill=True)
pdf.table_row(['D3', 'Trust + Authority', '15 Years in Indore. 500+ IIT/NEET Selections. Highest Rated Coaching on Google (4.9).'], widths)
pdf.table_row(['D4', 'Location + Convenience', 'Located in Vijay Nagar. Easy Parking. Metro Accessible. Morning & Evening Batches Available.'], widths, fill=True)
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 6, 'Pin Headlines: H1-H3 ko Pin Position 1, 2, 3 karein - Keyword hamesha dikhe', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.body_text('Ad Assets (Extensions) - SAB Enable karein:')
pdf.bullet_point('Sitelinks: "JEE Course", "NEET Course", "Faculty", "Results", "Contact"')
pdf.bullet_point('Callout: "Free Demo", "IITian Faculty", "Small Batches", "Doubt Sessions"')
pdf.bullet_point('Structured Snippets: "Courses: JEE, NEET, Foundation" | "Amenities: AC Classrooms, Library, Parking"')
pdf.bullet_point('Call Asset: Business Number (Call Tracking ke liye Google Forwarding Number ON rakhein)')
pdf.bullet_point('Location Asset: Google Business Profile Link karein - Map par dikhega')
pdf.bullet_point('Lead Form Asset: Search Ads me bhi Form dikhta hai - Mobile pe bahut Convert karta hai')

pdf.section_title('3.4 Bidding Strategy - Smart Bidding se shuru karein')
widths = [40, 55, 55]
pdf.table_row(['Phase', 'Strategy', 'Target'], widths, header=True)
pdf.table_row(['Week 1-2 (Learning)', 'Maximize Clicks\n(Max CPC Limit: Rs 15-25)', 'Data Collect karna,\nQuality Score Build karna'], widths)
pdf.table_row(['Week 3-4 (15+ Conversions)', 'Maximize Conversions', 'Volume badhana'], widths, fill=True)
pdf.table_row(['Month 2+ (30+ Conv/Month)', 'Target CPA (tCPA)', 'CPL Control -\nTarget = Current CPL x 0.9'], widths)
pdf.ln(3)
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 6, 'Target CPA jaldi mat daalein - Learning Phase me Algorithm ko Freedom chahiye. 30 Conversions/Month Minimum.', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)

pdf.section_title('3.5 Performance Max (PMax) - "Set & Forget" lekin Guardrails ke saath')
pdf.body_text('New Campaign -> Sales/Leads -> Performance Max')
pdf.bullet_point('Asset Groups (Creative Buckets): Asset Group 1: JEE Coaching, Asset Group 2: NEET Coaching (Separate Assets)')
pdf.bullet_point('Signals (Audience Hints) - MUST ADD: Customer List (Past Leads/Students - hashed), Website Visitors (180d, from GA4), Custom Segments: "People searching for JEE Coaching", Demographics: Parents 35-55, Students 16-20')
pdf.bullet_point('Exclusions (Critical): Brand Keywords (apna Brand Name - alag Campaign me rakhein), Negative Keywords (Same as Search), Placements: youtube.com, mail.google.com, play.google.com (agar Video Assets nahi hain), Age: <18, >60 (agar Relevant nahi)')
pdf.body_text('PMax Budget: Search Campaign ke 20-30% se shuru karein - ye Search ko Cannibalize kar sakta hai agar Monitor nahi karenge.')

pdf.section_title('3.6 Local Services Ads (LSA) - Service Business ke liye Game Changer')
pdf.body_text('Eligible Categories: Plumber, Electrician, AC Repair, Locksmith, Pest Control, House Cleaning, Movers, Roofing, HVAC, Appliance Repair, Garage Door, Tree Service, Window Cleaning, Pressure Washing, Junk Removal, Carpet Cleaning, Painter, Handyman')
pdf.bullet_point('localsearchads.google.com -> Check Eligibility -> Apply')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.cell(0, 6, 'Requirements:', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Google Business Profile (Verified, 10+ Reviews, 4.5+ Stars)')
pdf.bullet_point('Business License + Insurance Documents')
pdf.bullet_point('Background Check (Google karwata hai, Free)')
pdf.bullet_point('Service Areas Define karein (Pin Codes/Cities)')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 6, 'Why LSA?', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Top of Search - Search Ads se upar dikhta hai "Google Guaranteed" Badge ke saath')
pdf.bullet_point('Pay Per Lead - Click nahi, Call/Message/Booking par paisa lagta hai')
pdf.bullet_point('Trust Factor - Customer ko Google back karta hai, Conversion Rate 2-3x Search Ads')

pdf.section_title('3.7 Phase 3 Weekly Routine')
pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'Monday (30 Min):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Search Terms Report -> Negative Keywords Add karein (Weekly 20-50 Add honge shuru me)')
pdf.bullet_point('Quality Score Check: <5 wale Keywords -> Pause ya Improve Ad Relevance')
pdf.bullet_point('Budget Pacing: Month ka 70% Spend hua? Agar nahi -> Budget badhayein')

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'Friday (45 Min):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Conversion Data: Search -> Keywords -> Converting Keywords pehchanen -> Separate Ad Group me daalein + Budget badhayein')
pdf.bullet_point('PMax: Asset Group Performance -> Low Performing Assets Replace karein')
pdf.bullet_point('LSA: Lead Quality Check -> Dispute Invalid Leads (Google Refund deta hai)')
pdf.bullet_point('Auction Insights: Competitors kaun hain? Unke Ads dekhein -> Improve karein')

pdf.section_title('Phase 3 Completion Checklist')
items = [
    'Search Campaign: 4-6 Ad Groups, 15+ Keywords each (Quality Score >= 6)',
    'RSA: 15 Headlines + 4 Descriptions per Ad Group (Ad Strength: "Excellent")',
    'All Ad Assets (Sitelinks, Callouts, Call, Location, Lead Form) Enabled',
    'Negative Keywords List: 100+ (Weekly Growing)',
    'PMax: 2 Asset Groups + Signals + Exclusions',
    'LSA Applied (Agar Eligible)',
    'Blended CPL (Meta + Google) <= Target for 14 Days -> Phase 4 Ready'
]
for item in items:
    pdf.checklist_item(item)

# ===== PHASE 4 =====
pdf.add_page()
pdf.chapter_title('Phase 4: Optimization & Scale (Month 2+) - CPL Kam Karna, Budget Badhana')

pdf.section_title('4.1 Meta Optimization Playbook')
widths = [35, 55, 90]
pdf.table_row(['Problem', 'Diagnosis', 'Fix'], widths, header=True)
pdf.table_row(['CPL Badh Raha Hai', 'Creative Fatigue\n(Frequency > 3)', 'New Hooks + UGC Test karein'], widths)
pdf.table_row(['', 'Audience Saturated', 'Geo Expand karein / Lookalike banayein'], widths, fill=True)
pdf.table_row(['', 'Seasonality', 'Budget ghatayein, Offer badlein'], widths)
pdf.table_row(['Lead Quality Kharab', 'Form Fields Kam Hain', '1-2 Qualifying Fields Jodein'], widths)
pdf.table_row(['', 'Wrong Audience', 'Negative Audience (Bad Leads) Banayein'], widths, fill=True)
pdf.table_row(['', 'Hook Misleading', 'Honest Hook Likhein - "Free" mat likhein\nagar Free nahi hai'], widths)
pdf.table_row(['Spend Nahi Ho Raha', 'Bid/Cost Cap Bahut Kam', 'Cost Cap Badhayein / Maximize\nConversions Try Karein'], widths)
pdf.table_row(['', 'Audience Bahut Chhoti', 'Broad Karein, Interest Hataein'], widths, fill=True)
pdf.table_row(['', 'Creative Rejected/Flagged', 'Policy Check Karein, New Creative'], widths)
pdf.ln(3)

pdf.body_text('Scale Rules (Meta):')
pdf.bullet_point('Vertical Scale: Winner Ad Set Budget +20% har 3rd Day (Max 2x Original)')
pdf.bullet_point('Horizontal Scale: New Geo (5km -> 10km -> 15km), New Lookalikes (1% -> 3% -> 5%), New Creatives')
pdf.bullet_point('CBO (Campaign Budget Optimization): Jab 3+ Ad Sets Stable hon -> CBO On karein')

pdf.section_title('4.2 Google Optimization Playbook')
widths = [35, 55, 90]
pdf.table_row(['Problem', 'Diagnosis', 'Fix'], widths, header=True)
pdf.table_row(['High CPC, Low Volume', 'Low Quality Score', 'Ad Relevance + Landing Page\nExperience Improve Karein'], widths)
pdf.table_row(['High CPL', 'Wrong Keywords Converting', 'Search Terms -> Negative Keywords\nAggressively Add Karein'], widths, fill=True)
pdf.table_row(['', 'Landing Page Weak', 'Dedicated Landing Page Banayein\n(Unbounce/WordPress/Instapage)'], widths)
pdf.table_row(['Budget Underspend', 'Low Impression Share', 'Bid Badhayein / Target CPA Badhayein /\nKeywords Expand Karein'], widths)
pdf.table_row(['LSA Leads Invalid', 'Wrong Category / Area', 'Service Areas Tight Karein,\nCategory Review Karein'], widths, fill=True)
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 9.5)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 6, 'Landing Page Checklist (Google Ads ke liye Mandatory):', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
pdf.bullet_point('Above Fold: Headline = Keyword Match, Phone/WhatsApp Sticky, Trust Badges')
pdf.bullet_point('Load Speed: <3s (PageSpeed Insights > 70 Mobile)')
pdf.bullet_point('Mobile First: 80%+ Traffic Mobile se - Desktop par mat Design karo')
pdf.bullet_point('Form: Same as Meta Instant Form (Minimal Fields)')
pdf.bullet_point('UTM Parameters: Har Ad/Keyword me UTM daalein -> GA4 me Source/Medium Track ho')

pdf.set_font('DejaVu', 'B', 9)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 6, 'UTM Template:', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 8.5)
pdf.body_text('?utm_source=google&utm_medium=cpc&utm_campaign={campaignname}&utm_content={adgroupname}&utm_term={keyword}')

pdf.section_title('4.3 Attribution & Reporting - Kahan se kya aaya, pata hona chahiye')
pdf.body_text('Weekly Dashboard (Google Sheets / Looker Studio - Free):')

widths = [35, 25, 25, 25, 25, 25]
pdf.table_row(['Metric', 'Meta', 'G-Search', 'G-PMax', 'LSA', 'Total/Blended'], widths, header=True)
pdf.table_row(['Spend', 'Rs', 'Rs', 'Rs', 'Rs', 'Rs'], widths)
pdf.table_row(['Leads', '#', '#', '#', '#', '#'], widths, fill=True)
pdf.table_row(['CPL', 'Rs', 'Rs', 'Rs', 'Rs', 'Rs'], widths)
pdf.table_row(['Qualified Leads', '#', '#', '#', '#', '#'], widths, fill=True)
pdf.table_row(['CAC', 'Rs', 'Rs', 'Rs', 'Rs', 'Rs'], widths)
pdf.table_row(['ROAS/Revenue', 'Rs', 'Rs', 'Rs', 'Rs', 'Rs'], widths, fill=True)
pdf.ln(3)

pdf.body_text('Qualified Lead Definition likh lein Sales Team ke saath: "Budget >= Rs X, Area = Our Service Area, Decision Maker Spoke, Need = Our Service, Timeline <= 30 Days"')

pdf.section_title('4.4 Advanced Tactics (Month 3+)')
widths = [55, 25, 20, 70]
pdf.table_row(['Tactic', 'Platform', 'Effort', 'Impact'], widths, header=True)
pdf.table_row(['Server-Side Events (CAPI) Full Setup', 'Meta + Google', 'High', 'Data Quality -> Lower CPL'], widths)
pdf.table_row(['Offline Conversions Import', 'Meta + Google', 'Medium', 'CRM -> Ads -> Algorithm ko\nasli Sale Signal milta hai'], widths, fill=True)
pdf.table_row(['WhatsApp Business API +\nClick-to-WhatsApp Ads', 'Meta', 'Medium', 'Direct Chat -> Highest Intent'], widths)
pdf.table_row(['Call Tracking\n(Exotel/Knowlarity/CallRail)', 'Both', 'Medium', 'Call Recording + Attribution'], widths, fill=True)
pdf.table_row(['Creative Testing Framework', 'Meta', 'Ongoing', 'Systematic Winner Finding'], widths)
pdf.table_row(['Search + Meta Retargeting Sync', 'Both', 'Medium', 'Cross-Channel Frequency Control'], widths, fill=True)
pdf.ln(3)

# ===== 90-DAY ROADMAP =====
pdf.section_title('90-Day Roadmap Summary')
widths = [30, 55, 55, 30]
pdf.table_row(['Month', 'Focus', 'Key Milestone', 'Budget'], widths, header=True)
pdf.table_row(['Month 1', 'Setup + Meta Leads +\nGoogle Search', 'CPL <= Target\n(7 Days Stable)', 'Rs 15-25k'], widths)
pdf.table_row(['Month 2', 'Optimize + PMax + LSA\n+ Creative Testing', 'Blended CPL <= Target\n(14 Days)', 'Rs 25-40k'], widths, fill=True)
pdf.table_row(['Month 3', 'Scale + Offline Conv +\nCAPI Full + WhatsApp API', 'CAC <= Target,\nROAS >= 3x', 'Rs 40-75k'], widths)
pdf.ln(3)

# ===== TOOLS =====
pdf.section_title('Tools & Resources - Free/Low-Cost Stack')
widths = [40, 70, 50]
pdf.table_row(['Category', 'Tools', 'Cost'], widths, header=True)
pdf.table_row(['Creative', 'Canva Pro, CapCut, InShot, Remove.bg', 'Rs 4k/yr + Free'], widths)
pdf.table_row(['Landing Page', 'WordPress + Elementor / Instapage (Trial) / Unbounce', 'Rs 0-15k/mo'], widths, fill=True)
pdf.table_row(['Analytics', 'GA4 + GTM + Looker Studio', 'Free'], widths)
pdf.table_row(['Call Tracking', 'Exotel (Rs 1.5/min) / Knowlarity / CallRail ($45/mo)', 'Pay per use'], widths, fill=True)
pdf.table_row(['CRM (Lead Mgmt)', 'Google Sheets -> HubSpot Free / Freshsales Free / Ragic', 'Free - Rs 1k/mo'], widths)
pdf.table_row(['WhatsApp Business', 'WhatsApp Business App (Free) -> API (Rs 0.5-1/Conv)', 'Free Start'], widths, fill=True)
pdf.table_row(['Spy/Competitor', 'Meta Ad Library (Free), Google Ads Transparency (Free),\nSemrush (Trial)', 'Free'], widths)
pdf.ln(3)

# ===== TOP 10 MISTAKES =====
pdf.section_title('Top 10 Mistakes Beginners Karte Hain - Inse Bachein')
widths = [10, 45, 55, 70]
pdf.table_row(['#', 'Mistake', 'Consequence', 'Fix'], widths, header=True)
pdf.table_row(['1', 'Personal FB Account se Ads Chalana', 'Ban Risk, No Business Assets,\nNo Support', 'Business Manager Mandatory'], widths)
pdf.table_row(['2', 'Pixel bina CAPI ke Lagana', '40-60% Data Loss,\nAlgorithm Blind', 'CAPI Setup Day 1 Karein'], widths, fill=True)
pdf.table_row(['3', 'Smart Campaign (Google) /\nBoost Post (Meta) Chalana', 'Zero Control, Wasted Money,\nNo Learning', 'Expert Mode / Ads Manager Only'], widths)
pdf.table_row(['4', 'Negative Keywords Nahi Dalna\n(Google)', '30-50% Budget Waste par\nIrrelevant Clicks', 'Weekly Search Terms Review'], widths, fill=True)
pdf.table_row(['5', 'Form me Sirf Name + Phone Mangna', 'Junk Leads, Sales Team\nFrustrated', '2-3 Qualifying Fields Add Karein'], widths)
pdf.table_row(['6', 'Lead Milne ke 1 Ghante Baad Call Karna', '60%+ Conversion Drop', '5-Minute Rule - Automation/Team Setup'], widths, fill=True)
pdf.table_row(['7', 'Ek Hi Creative Mahino Chalana', 'Creative Fatigue -> CPL\n2-3x Badh Jata Hai', 'Weekly 1-2 New Creatives Test'], widths)
pdf.table_row(['8', 'Meta par Broad Audience Nahi Try Karna', 'Interest Targeting se CPM High,\nScale Limited', '60% Budget Broad Ko Dein'], widths, fill=True)
pdf.table_row(['9', 'Google par Broad Match Use Karna', 'Irrelevant Traffic,\nQuality Score Down', 'Exact + Phrase Only'], widths)
pdf.table_row(['10', 'Tracking Nahi Karna (UTM, Offline Conv)', 'Pata Nahi Kaun Sa Channel\nKaam Kar Raha Hai', 'Day 1 se UTM + CRM Link'], widths, fill=True)
pdf.ln(3)

# ===== FINAL MASTER CHECKLIST =====
pdf.section_title('Final Master Checklist - Print Kar Ke Diwar Par Lagayein')

pdf.set_font('DejaVu', 'B', 10)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 7, 'Foundation (Week 1)', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
foundation = [
    'Business Manager + 2FA + Backup Admin',
    'Meta Pixel + CAPI (Events Green)',
    'Google Ads Expert Mode Account',
    'GA4 + Enhanced Measurement',
    'GTM + 3 Tags (GA4 Config, Phone Click, WhatsApp Click)',
    'Ads <-> GA4 Linked + Conversions Imported',
    'Domain Verified (Meta + Google)',
    'Google Business Profile Optimized (Photos, Reviews, Services, Hours)'
]
for item in foundation:
    pdf.checklist_item(item)

pdf.set_font('DejaVu', 'B', 10)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 7, 'Meta Ads (Week 2-3)', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
meta = [
    'Campaign Structure: 1 Campaign = 1 Geo + Objective',
    '3-4 Ad Sets: Broad, Interest, Retarget, (Later Lookalike)',
    '3-4 Ads per Ad Set: Video, Carousel, Image, UGC',
    'Instant Form + Qualifying Fields + WhatsApp Thank You',
    'CPL Target Set + Cost Per Result Goal Bidding',
    'Weekly Routine: Mon (Optimize), Fri (Audit + New Creatives)'
]
for item in meta:
    pdf.checklist_item(item)

pdf.set_font('DejaVu', 'B', 10)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 7, 'Google Ads (Week 4)', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
google = [
    'Search Campaign: 4-6 Ad Groups (SKAG Light)',
    'RSA: 15 Headlines + 4 Descriptions per Ad Group (Pinned H1-H3)',
    'All Ad Assets Enabled (Sitelinks, Callouts, Call, Location, Lead Form)',
    'Negative Keywords List: 100+ (Weekly Growing)',
    'PMax: 2 Asset Groups + Signals + Exclusions',
    'LSA Applied (If Eligible)',
    'Weekly Routine: Mon (Search Terms), Fri (Keyword Audit + PMax)'
]
for item in google:
    pdf.checklist_item(item)

pdf.set_font('DejaVu', 'B', 10)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 7, 'Optimization & Scale (Month 2+)', new_x="LMARGIN", new_y="NEXT")
pdf.set_text_color(30, 30, 30)
pdf.set_font('DejaVu', '', 9.5)
opt = [
    'Blended CPL Stable <= Target (14 Days)',
    'Landing Page Built + UTM Tagged',
    'Offline Conversions Import Setup (CRM -> Ads)',
    'CAPI Full Setup (Server-Side All Events)',
    'WhatsApp Business API + Click-to-WhatsApp Ads',
    'Call Tracking Implemented',
    'Creative Testing Framework Documented',
    'Monthly Budget Plan + Scale Roadmap'
]
for item in opt:
    pdf.checklist_item(item)

# ===== LAST WORD =====
pdf.add_page()
pdf.chapter_title('LAST WORD - Shuru Kahan Se Karein? Aaj Hi Ye 3 Cheezein Karein:')
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 12)
pdf.set_text_color(0, 100, 60)
pdf.cell(0, 10, '1. Business Manager Banayein -> business.facebook.com (15 Min)', new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.cell(0, 10, '2. Pixel + CAPI Lagayein -> WordPress ho to "PixelYourSite" Plugin (30 Min)', new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.cell(0, 10, '3. Google Ads Expert Mode Account Kholein -> ads.google.com (10 Min)', new_x="LMARGIN", new_y="NEXT")
pdf.ln(8)

pdf.set_font('DejaVu', '', 10)
pdf.set_text_color(30, 30, 30)
pdf.body_text('Bas. Baaki Phase 1 poora karein, fir Phase 2. Perfect mat dhundho - Start karo, Data se seekho, Improve karo.')
pdf.ln(3)

pdf.set_font('DejaVu', 'B', 11)
pdf.set_text_color(180, 0, 0)
pdf.cell(0, 8, '"Aapka Competitor aaj Ads chala raha hai, Data Collect kar raha hai,', new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 8, 'Algorithm Train kar raha hai. Aap jitna der karenge, Gap utna badhega."', new_x="LMARGIN", new_y="NEXT")
pdf.ln(10)

pdf.set_font('DejaVu', 'B', 12)
pdf.set_text_color(0, 70, 130)
pdf.cell(0, 10, 'Chaliye Shuru Karte Hain!', align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)
pdf.set_font('DejaVu', '', 10)
pdf.set_text_color(60, 60, 60)
pdf.cell(0, 8, 'Kisi Step par atkein to puchen - Main Specific Help Karunga.', align='C', new_x="LMARGIN", new_y="NEXT")

# Save
output_path = '/data/data/com.termux/files/home/freellmapi/Local_Business_Ads_Complete_Guide_Hinglish.pdf'
pdf.output(output_path)
print(f'PDF saved to: {output_path}')
print(f'File size: {os.path.getsize(output_path) / 1024:.1f} KB')
