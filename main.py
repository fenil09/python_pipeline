import psycopg2
import logging
import sys

logging.basicConfig(
    level= logging.INFO,
    format='%(asctime)s- %(levelname)s- %(messages)s',
    handlers= [
        logging.FileHandler("pipeline_errors.log"),
    ]
)
# This block is basically helping us to setup a logfile that would be holding an set of erros occuring.


 # Database Setup

db_setting = {
    "host": "localhost",
    "database" : "simple_api",
    "user" : "user",
    "password" : "password",
    "port" : "5432"
  }

#  creating a mock data source for this case:
mock_api_source = [
{"first_name": "John", "last_name": "Doe", "email": "john.doe@example.com"},
{"first_name": "Mal-formed", "last_name": "Record", "email": "corrupt_email_address"},
{"first_name": "Jane", "last_name": "Smith", "email": "jane.smith@example.com"},
{"first_name": "avi", "last_name": "Smith", "email": "avi.smith@example.com"},
{"first_name": "avi", "last_name": "Smith", "email": "avi.smith@example.com"}
]

# lets try to connect with the database:

try:
    conn = psycopg2.connect(**db_setting)
    cursor = conn.cursor()
    conn.autocommit = False

    for row in mock_api_source:
        raw_email  = row.get("email", " ")
        raw_first = row.get("first_name"," ")
        raw_last = row.get("last_name"," ")

        try:
            # Transforming the data removing any issues from it
            if "@" not in raw_email:
                raise ValueError("Invalid email format: '{raw_email}'")
            
            # making the strings more standarize
            clean_name = f"{raw_first} {raw_last}".strip().title()
            clean_email = raw_email.strip().lower()

            # loading the data into the target source:

            insert_query = """
                INSERT INTO processed_customers (full_name, email)
                VALUES (%s, %s)
                ON CONFLICT (email) DO NOTHING;
            """ 
            cursor.execute(insert_query, (clean_name,clean_email))

        except ValueError as val_error:
                # Target specific data validation issues precisely
                logging.error(f"❌ Validation Failure | Row data: {row} | Reason: {val_error}")
                continue
        except Exception as row_error:
                # Catch-all for any other unexpected row issues (like unexpected Nulls or type errors)
                logging.error(f"⚠️ Unexpected Row Error | Row data: {row} | Reason: {row_error}")
                continue
        
    
    conn.commit()
    print("Pipeline completed")



except:
    if 'conn' in locals():
        conn.rollback()
 

