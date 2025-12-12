import sqlite3

con = sqlite3.connect("fakeNewsUpdated.db")
article = con.execute("SELECT * FROM fakenews ORDER BY RANDOM() LIMIT 1").fetchone()
print(article)

con.close()


