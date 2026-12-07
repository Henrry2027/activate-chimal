import sqlite3

conn = sqlite3.connect("instance/activate_chimal.db")
cur = conn.cursor()
cur.execute(
    """
    DELETE FROM novedades
    WHERE titulo IN (
        'Actividades y eventos',
        'Avisos importantes',
        'Participación comunitaria'
    )
    """
)
conn.commit()
print("Filas borradas:", cur.rowcount)
conn.close()