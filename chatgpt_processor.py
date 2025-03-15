#!/usr/bin/env python3
import json
import logging
import os
import glob
import subprocess
import string
import hashlib
import sqlite3

'''
ChatGPT Dataset Processor

This script processes ChatGPT conversation data by:
1. Creating a working directory with CHATGPT folder
2. Processing the downloaded ChatGPT dataset zip file
3. Converting conversations to three formats: JSON, HTML, and TEXT
4. Creating a SQLite database to store file information
5. Storing dialogue data in a separate database

Directory structure:
- CHATGPT/JSON - Individual conversation JSON files
- CHATGPT/HTML - HTML formatted conversations
- CHATGPT/TEXT - Plain text formatted conversations
'''

def clean_title(title):
    """Clean a title by removing invalid characters and spaces."""
    valid_chars = set(string.ascii_letters + string.digits + string.whitespace)
    cleaned_title = ''.join(char if char in valid_chars else '' for char in title)
    cleaned_title = cleaned_title.replace(' ', '')  # Replace spaces with empty string
    return cleaned_title.strip()

def make_path_exist(directory):
    """Create a directory if it doesn't exist."""
    path = os.path.join(os.getcwd(), directory)
    if not os.path.exists(path):
        os.makedirs(path)
        logging.info(f"Created directory: {path}")

def get_conversation_messages(conversation):
    """Extract messages from a conversation."""
    messages = []
    current_node = conversation.get('current_node')
    while current_node:
        node = conversation['mapping'][current_node]
        message = node.get('message')
        if (message and message.get('content') and 
            message['content'].get('content_type') == 'text' and
            len(message['content'].get('parts', [])) > 0 and 
            len(message['content']['parts'][0]) > 0 and
            (message['author']['role'] != 'system' or 
             message.get('metadata', {}).get('is_user_system_message'))):
            
            author = message['author']['role']
            if author == 'assistant':
                author = 'ChatGPT'
            elif author == 'system' and message['metadata'].get('is_user_system_message'):
                author = 'Custom user info'
            
            messages.append({'author': author, 'text': message['content']['parts'][0]})
        
        current_node = node.get('parent')
    
    return messages[::-1]  # Reverse to get chronological order

def get_conversation_result(json_data):
    """Format conversation data as a string."""
    result_str = ""
    for conversation in json_data:
        title = conversation.get('title', '')
        messages = get_conversation_messages(conversation)

        result_str += title + '\n'
        for message in messages:
            result_str += message['author'] + '\n' + message['text'] + '\n'
        result_str += '\n'

    return result_str

def convert_to_html(json_file, html_output_file):
    """Convert JSON conversation to HTML format."""
    with open(json_file, 'r', encoding='utf-8') as file:
        json_data = json.load(file)

    result_str = get_conversation_result(json_data)

    with open(html_output_file, "w", encoding='utf-8') as html_output:
        result_html = result_str.replace("/n", "XXXXXXX\n")
        result_html = result_html.replace("<", "&lt;")
        result_html = result_html.replace(">", "&gt;")
        for line in result_html.split("XXXXXXX"):
            line = line.replace("\n", "<br />\n")
            html_output.write(line)
    
    logging.info(f"Converted {json_file} to HTML: {html_output_file}")

def convert_to_txt(json_file, txt_output_file):
    """Convert JSON conversation to plain text format."""
    with open(json_file, 'r', encoding='utf-8') as file:
        json_data = json.load(file)

    result_str = get_conversation_result(json_data)

    with open(txt_output_file, "w", encoding='utf-8') as txt_output:
        result_txt = result_str.replace("/n", "XXXXXXX\n")
        for line in result_txt.split("XXXXXXX"):
            txt_output.write(line)
    
    logging.info(f"Converted {json_file} to TXT: {txt_output_file}")

def split_and_save_and_convert(conversations_file):
    """Split conversations file into individual files and convert to different formats."""
    directory1 = 'CHATGPT/JSON'
    make_path_exist(directory1)
    directory2 = 'CHATGPT/HTML'
    make_path_exist(directory2)
    directory3 = 'CHATGPT/TEXT'
    make_path_exist(directory3)
    
    try:
        with open(conversations_file, 'r', encoding='utf-8') as file:
            data = json.load(file)

        logging.info(f"Processing {len(data)} conversations from {conversations_file}")
        
        for conversation in data:
            title = conversation.get('title', 'Unknown_Title')
            title_with_underscores = clean_title(title)
            chapter_filename = f"{title_with_underscores}.json"
            chapter_filepath = os.path.join(directory1, chapter_filename)
            
            logging.info(f"Saving data for conversation '{title}' to {chapter_filepath}")
            
            with open(chapter_filepath, 'w', encoding='utf-8') as chapter_file:
                json.dump([conversation], chapter_file, indent=2)

            # Convert JSON to HTML
            html_output_file = os.path.join(directory2, f"{title_with_underscores}.html")
            convert_to_html(chapter_filepath, html_output_file)

            # Convert JSON to TXT
            txt_output_file = os.path.join(directory3, f"{title_with_underscores}.txt")
            convert_to_txt(chapter_filepath, txt_output_file)

    except FileNotFoundError:
        logging.error(f"File not found: {conversations_file}")
    except json.JSONDecodeError:
        logging.error(f"Error decoding JSON in file: {conversations_file}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")

def calculate_hash(file_path):
    """Calculate SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as file:
        while chunk := file.read(8192):  # Read in 8KB chunks
            sha256.update(chunk)
    return sha256.hexdigest()

def insert_file(db_path, filename, content, text_content, hash_value, file_format):
    """Insert a file into the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO files (filename, content, text_content, hash_value, format) VALUES (?, ?, ?, ?, ?)',
                  (filename, content, text_content, hash_value, file_format))
    conn.commit()
    conn.close()
    logging.info(f"Inserted file into database: {filename}")

def insert_text_files(directory, db_path):
    """Insert text files from a directory into the database."""
    for filename in os.listdir(directory):
        if filename.endswith('.txt'):
            file_path = os.path.join(directory, filename)
            with open(file_path, 'rb') as file:
                logging.info(f"Processing file: {file_path}")
                file_content = file.read()

            text_content = file_content.decode('utf-8', errors='ignore')
            hash_value = calculate_hash(file_path)
            insert_file(db_path, filename, file_content, text_content, hash_value, 'txt')
            logging.info(f"Inserted: {filename}")

def connect_to_database(database_name):
    """Connect to the SQLite database."""
    try:
        conn = sqlite3.connect(database_name)
        logging.info(f"Connected to the database: {database_name}")
        return conn
    except Exception as e:
        logging.error(f"Failed to connect to the database: {e}")
        return None

def create_table(conn):
    """Create the dialogue table in the database."""
    try:
        if conn:
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS dialogue (
                id INTEGER PRIMARY KEY,
                user_ChatGPT_PAIR TEXT,
                user_ChatGPT_PAIRb BLOB
            )''')
            conn.commit()
            logging.info("Table 'dialogue' created successfully.")
    except Exception as e:
        logging.error(f"Failed to create table 'dialogue': {e}")

def insert_dialogue(conn, dialogue_data):
    """Insert dialogue data into the database."""
    try:
        if conn:
            c = conn.cursor()
            c.execute("INSERT INTO dialogue (user_ChatGPT_PAIR, user_ChatGPT_PAIRb) VALUES (?,?)", 
                     (dialogue_data, dialogue_data.encode('utf-8')))
            conn.commit()
            logging.debug("Dialogue inserted into the database successfully.")
    except Exception as e:
        logging.error(f"Failed to insert dialogue into the database: {e}")

def setup_files_database(db_path):
    """Set up the files database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create a table to store file information
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY,
        filename TEXT NOT NULL,
        content BLOB NOT NULL,
        text_content TEXT NOT NULL,
        hash_value TEXT NOT NULL,
        format TEXT NOT NULL
    )
    ''')

    # Commit changes and close the connection
    conn.commit()
    conn.close()
    logging.info(f"Created database: {db_path}")

def process_conversations_to_dialogue_db(input_file, output_file, db_name):
    """Process conversations file to dialogue database."""
    # First convert the JSON to text
    convert_to_txt(input_file, output_file)
    
    # Then process the text file for the dialogue database
    with open(output_file, "r") as data:
        lines = data.read()
    
    with open("conversations.txt", "w") as insert:
        line = lines.replace("user\n", "CHAT_DIALOGUEuser\n")
        insert.write(line)
    
    # Read the file and insert dialogue into the database
    try:
        with open("conversations.txt", "r") as file:
            file_contents = file.read()
            dialogue_parts = file_contents.split("CHAT_DIALOGUE")
            
            conn = connect_to_database(db_name)
            if conn:
                create_table(conn)
                for i, dialogue_part in enumerate(dialogue_parts):
                    if dialogue_part.strip():  # Skip empty parts
                        insert_dialogue(conn, dialogue_part.strip())
                        if i % 10 == 0:  # Print progress indicator every 10 entries
                            print(".", end="-")
                conn.close()
                print("\nDialogue processing completed.")
    except Exception as e:
        logging.error(f"An error occurred while reading or processing the file: {e}")

def main():
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("chatgpt_processor.log"),
            logging.StreamHandler()
        ]
    )
    
    # Create main CHATGPT directory
    make_path_exist('CHATGPT')
    
    # Set up databases
    files_db_path = 'CHATGPT_files.db'
    dialogue_db_path = 'dialogueEXP2.db'
    setup_files_database(files_db_path)
    
    # Define input and output files
    conversations_file_path = 'CHATGPT/conversations.json'
    temp_txt_output = "conversations_2_text.txt"
    
    # Check if the conversations.json file exists
    if not os.path.exists(conversations_file_path):
        logging.warning(f"The file {conversations_file_path} does not exist. Please place your ChatGPT dataset in the CHATGPT directory.")
        logging.info("You may need to unzip your ChatGPT dataset first.")
        return
    
    # Process the conversations
    logging.info("Starting to process conversations...")
    split_and_save_and_convert(conversations_file_path)
    
    # Insert text files into the database
    logging.info("Inserting text files into the database...")
    input_folder = 'CHATGPT/TEXT'
    insert_text_files(input_folder, files_db_path)
    
    # Process conversations to dialogue database
    logging.info("Processing conversations to dialogue database...")
    process_conversations_to_dialogue_db(conversations_file_path, temp_txt_output, dialogue_db_path)
    
    logging.info("All processing completed successfully!")

if __name__ == "__main__":
    main()
