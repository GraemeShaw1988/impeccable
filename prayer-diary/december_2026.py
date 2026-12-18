"""Prayer Diary, December 2026: the month's content.

Copy this file for each new month, change YEAR/MONTH and the prompts, then run:
    python scripts/build_diary.py december_2026.py out/

Each entry is (day, label, prompt). Leave label "" to show the weekday only;
give a label to add it after the weekday (e.g. "Christmas Day").
"""
YEAR, MONTH = 2026, 12
DOC_NAME = "PFS_Prayer_Diary_December_2026"

INTRO = "Daily prompts to guide your prayers for people in prison.\nThank you for praying with us."

DAYS = [
    (1, "", "Today the Big Give Angel Tree Christmas appeal begins. Pray that people would respond generously, helping us continue to share hope with people in prison and their families this Christmas and throughout the year."),
    (2, "", "Give thanks for Prison Fellowship groups, volunteers and local churches supporting prison ministry across Scotland. Pray that relationships with chaplaincy teams would continue to grow and open doors for sharing the hope of Jesus."),
    (3, "", "Today is the International Day of Persons with Disabilities. Pray for people in prison living with disabilities or additional support needs. Ask that they would be treated with dignity and receive the care, understanding and practical help they need."),
    (4, "", "Pray for people seeking to make amends for the harm caused by their actions. Ask that God would bring healing to victims of crime and help those carrying regret to take positive steps towards change and restoration."),
    (5, "", "Pray for everyone taking part in Bible studies and faith groups in prison. Ask that God would speak through His Word and give people courage to follow Jesus more closely."),
    (6, "", "Give thanks for churches across Scotland that support prison ministry through prayer, volunteering and financial support. Pray that they would be encouraged as they share God’s love with people affected by imprisonment."),
    (7, "", "Pray for Angel Tree preparations. Ask that gifts would be wrapped, delivered and received safely, and that every child would know they are loved and remembered."),
    (8, "", "Pray for Bible study groups, fellowship meetings and Christian courses taking place in Scottish prisons. Ask that participants would find friendship, belonging and a deeper faith in Christ."),
    (9, "", "Pray for the Christmas Party for families connected with HMP Kilmarnock. Ask that families would enjoy time together, make happy memories and experience support during the Christmas season."),
    (10, "", "Pray for everyone spending their first Christmas in prison. Ask that God would bring comfort, peace and hope as they face a season that can feel lonely and difficult."),
    (11, "", "Give thanks for the donation of eighteen e-bikes for children connected to HMP Barlinnie and HMP Low Moss. Pray that these gifts would bring joy to families and remind them that they are not forgotten."),
    (12, "", "Reflecting on Isaiah’s promise of beauty instead of ashes, pray for people rebuilding their lives after trauma, addiction or poor choices. Ask that God would renew hope and restore what has been broken."),
    (13, "", "Give thanks for carol services taking place in prisons across Scotland. Pray that those attending would hear the Christmas message afresh and discover the hope found in Jesus."),
    (14, "", "Pray for Prison Fellowship Scotland as opportunities continue to grow. Ask God for wisdom, resources and open doors to share hope in more prisons and communities."),
    (15, "", "Pray for the HMP Castle Huntly carol service and the Recovery Café carol service at HMP Low Moss today. Ask that all who attend would know God’s peace and encouragement and hear the good news of Christmas."),
    (16, "", "Pray for chaplaincy teams serving in prisons across Scotland. Give thanks for the care, encouragement and support they offer each day, and ask that God would strengthen them as they support people who are grieving, struggling or seeking hope."),
    (17, "", "Pray for parents in prison missing their children this Christmas. Ask that family relationships would be strengthened and that children would know they are loved and remembered. Give thanks for the Alpha Course at HMP Kilmarnock as it concludes today, and pray that those who have taken part would continue to grow in faith."),
    (18, "", "Pray for the Lilias Christmas Party and for everyone working hard to support people affected by imprisonment during the festive season. Give thanks for practical expressions of kindness and care."),
    (19, "", "Pray for people seeking freedom from addiction and destructive habits. Ask that God would strengthen them as they take positive steps towards recovery and change."),
    (20, "", "Pray for the Bella Centre carol service today and for the Staff Children’s Christmas Party at HMP Kilmarnock. Ask that all who attend would hear the Christmas message of hope and experience God’s peace, encouragement and joy."),
    (21, "", "As staff and volunteers prepare for Christmas, pray that they would find rest, joy and time with loved ones. Give thanks for all they have contributed throughout the year."),
    (22, "", "Pray for the HMP Kilmarnock carol services and for prison staff working over Christmas. Give thanks for volunteers supporting today’s services, and ask that all who attend would know strength, encouragement and the hope of Christ this Christmas."),
    (23, "", "Pray for local Prison Fellowship groups, churches and supporters. Give thanks for their faithful service and ask that God would continue to guide and encourage them."),
    (24, "Christmas Eve", "Pray for children missing a parent in prison. Ask that they would experience love, encouragement and joy, and that Angel Tree gifts would remind them they are remembered. Pray also for families facing financial pressures and uncertainty this Christmas, asking that they would receive the practical support, care and hope they need."),
    (25, "Christmas Day", "Give thanks for the birth of Jesus Christ, our Saviour. Pray especially for people in prison, their families, prison staff and chaplains, that they would know the peace, hope and love of God today."),
    (26, "Boxing Day", "Pray for people who feel forgotten, alone or are grieving during the Christmas period. Ask that they would know God’s presence and find friendship, encouragement and support. Pray especially for people in prison experiencing bereavement and for those walking alongside them."),
    (27, "", "Pray for everyone gathering for worship in the days between Christmas and New Year. Ask that they would encounter the peace, hope and comfort of Jesus."),
    (28, "", "Pray for people preparing for release and for those rebuilding relationships with family members. Ask for wisdom, support and opportunities for a fresh start."),
    (29, "", "Pray for Bible study groups and Christian fellowship in prisons. Give thanks for volunteers who lead faithfully and ask that lives would continue to be transformed through God’s Word."),
    (30, "", "Pray for new volunteers, supporters and chaplaincy partnerships in the year ahead. Ask that God would provide the people and resources needed for future ministry."),
    (31, "Hogmanay", "As 2026 comes to a close, give thanks for every life touched through prison ministry this year. Pray that 2027 would bring more hope, faith, restoration and opportunities to share the love of Christ with people in prison and their families."),
]

VERSE = "Rejoice always, pray continually, give thanks in all circumstances; for this is God’s will for you in Christ Jesus."
VERSE_REF = "1 Thessalonians 5:16–18 (NIV)"

PRAYERMATE_URL = "praynow4.org/\nprisonfellowshipscotland"
CHARITY_LINE = "Scottish Charitable Incorporated Organisation, charity no. SC002222"

# Live PDFs on the website
PDF_URL = "https://www.pfscotland.org/s/Prayer-Diary-December-2026.pdf"
LARGE_PRINT_URL = "https://www.pfscotland.org/s/December-2026-Large-Print.pdf"
