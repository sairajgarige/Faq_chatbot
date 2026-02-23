import mysql.connector
from mysql.connector import Error
import logging

class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='', database='faq_chatbot'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.connect()

    def connect(self):
        """
        Establish connection to MySQL database.
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection.is_connected():
                print("Connected to MySQL database")
                self.create_table_if_not_exists()
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            logging.error(f"Error connecting to MySQL: {e}")

    def create_table_if_not_exists(self):
        """
        Create the chat_logs table if it doesn't exist.
        """
        create_table_query = """
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INT PRIMARY KEY AUTO_INCREMENT,
            user_message TEXT,
            bot_response TEXT,
            similarity FLOAT,
            method VARCHAR(50),
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(create_table_query)
            self.connection.commit()
            print("Table chat_logs created or already exists")
        except Error as e:
            print(f"Error creating table: {e}")
            logging.error(f"Error creating table: {e}")

    def log_interaction(self, user_message, bot_response, similarity, method):
        """
        Log a chat interaction to the database.
        """
        insert_query = """
        INSERT INTO chat_logs (user_message, bot_response, similarity, method)
        VALUES (%s, %s, %s, %s)
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(insert_query, (user_message, bot_response, similarity, method))
            self.connection.commit()
            print("Interaction logged successfully")
        except Error as e:
            print(f"Error logging interaction: {e}")
            logging.error(f"Error logging interaction: {e}")

    def close(self):
        """
        Close the database connection.
        """
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")