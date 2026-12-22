"""Prayer Diary, January 2027: the month's content.

Dated events and requests supplied for January; remaining days are general prompts
in the PFS house style.
Each entry is (day, label, prompt); the weekday is added automatically.
Build:  python scripts/build_diary.py january_2027.py out/
"""
YEAR, MONTH = 2027, 1
DOC_NAME = "PFS_Prayer_Diary_January_2027"

INTRO = "Daily prompts to guide your prayers for people in prison.\nThank you for praying with us."

DAYS = [
    (1, "New Year’s Day", "As a new year begins, pray for men and women in prison and their families. Ask that 2027 would bring fresh opportunities, positive steps forward and a real sense that they are not forgotten."),
    (2, "", "Pray for chaplaincy teams as they return to their usual routines after the festive period. Pray especially for the chaplaincy team as it starts to plan ahead for Jill moving into her new post in the coming months."),
    (3, "", "Give thanks for everyone gathering for worship in prisons across Scotland today. Pray that people would feel welcome, hear God speak to them and know His presence with them through the week."),
    (4, "", "Pray for people who left prison over Christmas and New Year. Ask that they would find safe accommodation, steady support in the community and the courage to keep taking the next step."),
    (5, "", "Pray for children going back to school with a parent in prison. Ask that teachers and friends would be kind, and that families would find good ways to stay close."),
    (6, "Epiphany", "As the wise men followed the star to Jesus, pray for people in prison who are searching for faith. Pray also for today’s meeting with a church about the work of Prison Fellowship Scotland, that it would be encouraging and fruitful."),
    (7, "", "Pray for the Alpha course beginning today at HMP Kilmarnock. Ask that those taking part would feel welcome as they explore faith together. Pray too for today’s Zoom meeting with coordinators from each establishment about statistics."),
    (8, "", "January can be a hard month. Pray for people in prison who are feeling low, anxious or alone. Ask that they would receive the right support and know they are valued."),
    (9, "", "Today there is an information session at Home Church. Pray that those who come would hear about the work of Prison Fellowship Scotland and think about how they might pray or get involved."),
    (10, "", "Give thanks for churches across Scotland that pray for people affected by imprisonment. Ask that their prayers and practical support would continue to make a difference this year."),
    (11, "", "Pray for Tracey as she attends a Trauma Healing course from today until 14 January. Ask that it would equip her to support people carrying deep hurt, and that God would refresh her too."),
    (12, "", "Pray for victims of crime and for communities affected by harm. Ask that they would receive the support they need and find healing, safety and peace in their own time."),
    (13, "", "Pray for people held on remand and waiting for their case to be heard. Ask for patience, peace and practical help for them and their families during a time of uncertainty."),
    (14, "", "Give thanks for prison officers and NHS staff working in prisons, where many teams are short of staff. Ask that posts would be filled, that those covering gaps would be supported, and that people in prison would receive the care they need."),
    (15, "", "Give thanks for every child who received an Angel Tree gift at Christmas and for everyone who gave so generously. Pray that families would continue to feel remembered through the year."),
    (16, "", "Pray for N, who needs support both in prison and in the community as he learns to manage impulsive behaviour. Ask that the right people would walk alongside him, and that he would grow in patience and self-control."),
    (17, "", "Give thanks for the local Prison Fellowship groups that meet in churches across Scotland. Pray that God would guide their plans for the year and bring new people to join them in prayer."),
    (18, "Week of Prayer for Christian Unity", "Give thanks for Christians of every tradition who serve in Scotland’s prisons, and for chaplains, volunteers and churches working together. Pray that this unity would be a witness to God’s love."),
    (19, "", "Pray for today’s meeting with a church about the work of Prison Fellowship Scotland. Ask that the conversation would be open and encouraging, and that God would show the church how it could support people affected by imprisonment."),
    (20, "", "Pray for older people in prison, who often find prison life much harder than younger people do. Ask that they would receive good care, companionship and the practical help they need."),
    (21, "", "Today the men’s fellowship group meets at HMP Greenock. Pray that those who come would find friendship and encouragement, and grow in faith as they share and pray together."),
    (22, "", "The Prison Fellowship Scotland team has a planning day today. Ask God for wisdom, unity and clear direction as the team looks ahead to the year and the people it serves."),
    (23, "", "Pray for people serving long sentences. Ask that they would find purpose in each day, keep meaningful contact with the people they love and know that God has not forgotten them."),
    (24, "", "Pray for parents in prison and their children. Ask that visits, video calls and letters would help family relationships grow stronger, even across distance and difficulty."),
    (25, "", "Pray for Tracey as she meets with the Bible Society today about the work of Prison Fellowship Scotland. Ask that the conversation would be fruitful and that God would guide whatever comes from it."),
    (26, "", "Give thanks for the fellowship groups meeting at HMP Barlinnie today, and for everyone who makes them possible. Pray that all who take part would know God’s presence and grow in faith."),
    (27, "Holocaust Memorial Day", "Remember the millions who were murdered in the Holocaust and in later genocides. Pray against hatred and prejudice in every form, and that every person, including people in prison, would be treated with dignity."),
    (28, "", "Pray for people preparing for release. Ask that throughcare, housing and employment support would be in place, and that churches would welcome them warmly."),
    (29, "", "Pray for S as he continues treatment for cancer. Give thanks that he has had longer than expected, and ask that he would know God’s comfort, good medical care and the support of people around him."),
    (30, "", "Continue to pray for the building of the new prison. Ask that it would be fit for purpose: a place where people are treated with dignity and given real opportunities to change."),
    (31, "", "As January ends, give thanks for everyone who prays with us. Pray that people in prison and their families would know, through this month and beyond, that they are loved and remembered."),
]

# The public web version uses these prompts instead, so personal requests stay in print only.
WEB_OVERRIDES = {
    16: "Pray for people in prison working to overcome drug and alcohol addiction. Ask that recovery groups and health teams would be well supported, and that each person would find strength for each day.",
    29: "Give thanks for answered prayer and every encouragement over the past year. Pray that the stories of changed lives would strengthen the faith of everyone involved in this work.",
}

VERSE = "Because of the Lord’s great love we are not consumed, for his compassions never fail. They are new every morning; great is your faithfulness."
VERSE_REF = "Lamentations 3:22–23 (NIV)"

PRAYERMATE_URL = "praynow4.org/\nprisonfellowshipscotland"
CHARITY_LINE = "Scottish Charitable Incorporated Organisation, charity no. SC002222"

# Where the PDFs will live once uploaded to Squarespace (upload them with exactly these file names).
PDF_URL = "https://www.pfscotland.org/s/Prayer-Diary-January-2027.pdf"
LARGE_PRINT_URL = "https://www.pfscotland.org/s/Prayer-Diary-January-2027-Large-Print.pdf"

# ---- Email to supporters (scripts/build_email.py) ----
EMAIL_SUBJECT = "Pray with us this January"
EMAIL_PREVIEW = "A new year of prayer: Alpha begins at HMP Kilmarnock, plus a prayer for every day of the month."
EMAIL_OPENING = [
    "Thank you for praying with us for our prisons, and everyone connected with them. Here’s January’s Prayer Diary.",
    "As a new year begins, we pray for fresh starts: for men and women in prison and their families, for people who left prison over Christmas, and for chaplaincy teams settling back into their routines. We also pray for the Alpha course starting at HMP Kilmarnock, and for fellowship groups at HMP Greenock and HMP Barlinnie.",
]
# Dates to pick out (day, title). Keep personal requests out: emails get forwarded.
EMAIL_HIGHLIGHTS = [
    (7, "Alpha begins at HMP Kilmarnock"),
    (18, "Week of Prayer for Christian Unity"),
    (21, "Men’s fellowship group at HMP Greenock"),
    (22, "Our team planning day"),
    (26, "Fellowship groups at HMP Barlinnie"),
]
