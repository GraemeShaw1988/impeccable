"""Prayer Diary, January 2027: the month's content.

DRAFT. These prompts are general placeholders written in the PFS house style.
Replace or adjust them with this month's real events, services and requests.
Each entry is (day, label, prompt); the weekday is added automatically.
Build:  python scripts/build_diary.py january_2027.py out/
"""
YEAR, MONTH = 2027, 1
DOC_NAME = "PFS_Prayer_Diary_January_2027"

INTRO = "Daily prompts to guide your prayers for people in prison.\nThank you for praying with us."

DAYS = [
    (1, "New Year’s Day", "As a new year begins, pray for men and women in prison and their families. Ask that 2027 would bring fresh opportunities, positive steps forward and a real sense that they are not forgotten."),
    (2, "", "Pray for chaplaincy teams as they return to their usual routines after the festive period. Ask that God would refresh them and give them wisdom as they support people through the weeks ahead."),
    (3, "", "Pray for everyone gathering for worship in prisons across Scotland today. Ask that people would feel welcome, hear God speak to them and know His presence with them through the week."),
    (4, "", "Pray for people who left prison over Christmas and New Year. Ask that they would find safe accommodation, steady support in the community and the courage to keep taking the next step."),
    (5, "", "Pray for children going back to school with a parent in prison. Ask that teachers and friends would be kind, and that families would find good ways to stay close."),
    (6, "Epiphany", "As the wise men followed the star to Jesus, pray for people in prison who are searching for meaning and faith. Ask that God would guide them and meet them where they are."),
    (7, "", "Pray for prison staff working long shifts through the winter months. Ask for their safety, good health and wellbeing, and give thanks for the care many of them show each day."),
    (8, "", "January can be a hard month. Pray for people in prison who are feeling low, anxious or alone. Ask that they would receive the right support and know they are valued."),
    (9, "", "Give thanks for Prison Fellowship Scotland volunteers and the time they give week after week. Pray that they would feel encouraged and rested as a new year of visits and groups begins."),
    (10, "", "Pray for churches across Scotland that pray for people affected by imprisonment. Ask that their prayers and practical support would continue to make a difference this year."),
    (11, "", "Pray for the Sycamore Tree courses planned for the year ahead. Ask that participants would think honestly about the harm caused by crime and take meaningful steps towards change."),
    (12, "", "Pray for victims of crime and for communities affected by harm. Ask that they would receive the support they need and find healing, safety and peace in their own time."),
    (13, "", "Pray for people held on remand and waiting for their case to be heard. Ask for patience, peace and practical help for them and their families during a time of uncertainty."),
    (14, "", "Pray for people in prison working to overcome drug and alcohol addiction. Ask that recovery groups and health teams would be well supported, and that each person would find strength for each day."),
    (15, "", "Give thanks for every child who received an Angel Tree gift at Christmas and for everyone who gave so generously. Pray that families would continue to feel remembered through the year."),
    (16, "", "Pray for young people in custody. Ask that they would be surrounded by good role models and positive opportunities, and that they would discover gifts and hopes for the future."),
    (17, "", "Pray for local Prison Fellowship groups meeting in churches across Scotland. Ask that God would guide their plans for the year and bring new people to join them in prayer."),
    (18, "Week of Prayer for Christian Unity", "Pray for Christians of every tradition who serve in Scotland’s prisons. Give thanks for chaplains, volunteers and churches working together, and ask that this unity would be a witness to God’s love."),
    (19, "", "Pray for women in prison and in the Community Custody Units at the Lilias Centre and the Bella Centre. Ask that they would know dignity, support and hope for life after custody."),
    (20, "", "Pray for older people in prison and for those living with long-term health conditions. Ask that they would receive good care, companionship and the practical help they need."),
    (21, "", "Pray for people in prison taking part in education, training and work. Give thanks for every qualification gained, and ask that these skills would open doors after release."),
    (22, "", "Pray for Bible study groups taking place in prisons this month. Ask that God would speak through His Word and that those taking part would grow in faith and friendship."),
    (23, "", "Pray for people serving long sentences. Ask that they would find purpose in each day, keep meaningful contact with the people they love and know that God has not forgotten them."),
    (24, "", "Pray for parents in prison and their children. Ask that visits, video calls and letters would help family relationships grow stronger, even across distance and difficulty."),
    (25, "", "Pray for those making decisions about justice in Scotland, including the Scottish Government and the Scottish Prison Service (SPS). Ask for wisdom, compassion and a focus on safer communities."),
    (26, "", "Pray for the Prison Fellowship Scotland team as plans for 2027 take shape. Ask God for wisdom, the right resources and open doors to support people in prison and their families."),
    (27, "Holocaust Memorial Day", "Remember the millions who were murdered in the Holocaust and in later genocides. Pray against hatred and prejudice in every form, and that every person, including people in prison, would be treated with dignity."),
    (28, "", "Pray for people preparing for release. Ask that throughcare, housing and employment support would be in place, and that churches would welcome them warmly."),
    (29, "", "Give thanks for answered prayer and every encouragement over the past year. Pray that the stories of changed lives would strengthen the faith of everyone involved in this work."),
    (30, "", "Pray for people thinking about volunteering with Prison Fellowship Scotland. Ask that God would guide them, and that new volunteers would be well trained and supported."),
    (31, "", "As January ends, give thanks for everyone who prays with us. Pray that people in prison and their families would know, through this month and beyond, that they are loved and remembered."),
]

VERSE = "Because of the Lord’s great love we are not consumed, for his compassions never fail. They are new every morning; great is your faithfulness."
VERSE_REF = "Lamentations 3:22–23 (NIV)"

PRAYERMATE_URL = "praynow4.org/\nprisonfellowshipscotland"
CHARITY_LINE = "Prison Fellowship Scotland is a Scottish charity, no. [VERIFY SC number]"
