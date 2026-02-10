import psycopg2

conn = psycopg2.connect('postgresql://postgres:Neju098%21%3F@localhost:5432/course_enrollment')
cur = conn.cursor()
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
tables = cur.fetchall()
print('Tables created:', tables)
conn.close()