import psycopg2

class Database:
    def __init__(self, dsn):
        self.conn = psycopg2.connect(dsn)
        self._init_table()

    def _init_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS processed_events (
            id SERIAL PRIMARY KEY,
            event_id INTEGER,
            mail VARCHAR(255),
            name VARCHAR(255),
            departure VARCHAR(50),
            destination VARCHAR(50),
            start_date TIMESTAMP,
            end_date TIMESTAMP
        );
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
        self.conn.commit()

    def insert_event(self, event: dict):
        query = """
        INSERT INTO processed_events (event_id, mail, name, departure, destination, start_date, end_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
        """
        trip = event.get('trip', {})
        values = (
            event.get('id'), event.get('mail'), event.get('name'),
            trip.get('departure'), trip.get('destination'),
            trip.get('start_date'), trip.get('end_date')
        )
        with self.conn.cursor() as cur:
            cur.execute(query, values)
        self.conn.commit()