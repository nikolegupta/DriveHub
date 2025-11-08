# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
Created on Fri Nov  7 16:37:29 2025

@author: panka
"""

import pandas as pd
import numpy as np
import os
import sys
import random
import sqlite3 # New import for database functionality

# --- Database Setup ---
DB_NAME = 'feedback.db'

def initialize_database():
    """Initializes the SQLite database and creates the feedbacks table."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Create the feedbacks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedbacks (
                buyer_id TEXT,
                name TEXT,
                rating INTEGER,
                showroom_id TEXT,
                feedback TEXT
            )
        ''')
        conn.commit()
        conn.close()
        print(f"Database '{DB_NAME}' initialized successfully.")
    except sqlite3.Error as e:
        print(f"Database Error during initialization: {e}")

# Call the initialization on script start
initialize_database()

# --- File and Header Definitions ---
# These constants define the filenames and expected column orders.
BUYERS_FILE = 'buyers.csv'
SHOWROOMS_FILE = 'showrooms.csv'
# FEEDBACK_FILE is removed, replaced by DB_NAME
LINKED_CAR_DATA_FILE = 'cars.csv'

# Column headers. Pandas will use these when creating new files.
BUYER_HEADERS = ['user id','name', 'state', 'age', 'gender', 'contact number', 'email address',  'password']
SHOWROOM_HEADERS = ['showroom_id', 'showroom_name', 'location', 'password']
# FEEDBACK_HEADERS is removed, replaced by SQL table schema
CAR_HEADERS = [
    'index', 'car_name', 'brand', 'model', 'vehicle_age', 'km_driven',
    'fuel_type', 'transmission_type', 'mileage', 'engine', 'max_power',
    'seats', 'selling_price', 'showroom_id', 'status', 'rating', 'car_id'
]

# --- Pandas Helper Function: Read a CSV into a DataFrame ---
def read_csv_to_df(filename, headers):
    """
    Reads a CSV file into a Pandas DataFrame.
    If the file doesn't exist or is empty, returns an empty DataFrame
    with the specified headers.
    """
    if not os.path.exists(filename):
        # Return an empty DataFrame with the correct columns
        return pd.DataFrame(columns=headers)
    try:
        df = pd.read_csv(filename)
        # Standardize 'user id' column name
        if 'user id' not in df.columns and 'user_id' in df.columns:
              df.rename(columns={'user_id': 'user id'}, inplace=True)
        return df
    except pd.errors.EmptyDataError:
        # File exists but is empty
        return pd.DataFrame(columns=headers)
    except Exception as e:
        print(f"\n ERROR: Could not read file {filename}. Reason: {e}")
        return pd.DataFrame(columns=headers)

# --- Pandas Helper Function: Write a DataFrame to a CSV ---
def write_df_to_csv(filename, df):
    """
    Overwrites a CSV file with a new DataFrame.
    `index=False` is crucial to avoid saving the DataFrame's index.
    """
    try:
        df.to_csv(filename, index=False)
        return True
    except IOError as e:
        print(f"\n ERROR: Could not write to file {filename}. Reason: {e}")
        return False
    except Exception as e:
        print(f"\n ERROR: An unexpected error occurred: {e}")
        return False

# --- Pandas Helper Function: Append a new row (as a dict) to a CSV ---
def append_dict_to_csv(filename, data_dict):
    """
    Appends a single row of data (as a dictionary) to a CSV file.
    Creates the file and writes the header if it doesn't exist.
    """
    file_exists = os.path.exists(filename)
    # Convert the single row dictionary to a DataFrame
    df = pd.DataFrame([data_dict])
    try:
        # 'a' mode appends. Write header only if file is new.
        df.to_csv(filename, mode='a', header=not file_exists, index=False)
        return True
    except IOError as e:
        print(f"\n ERROR: Could not write to file {filename}. Reason: {e}")
    except Exception as e:
        print(f"\n ERROR: An unexpected error occurred: {e}")
    return False

# --- Helper Function: Print Car Details ---
def print_car_details(car_series):
    """
    Helper function to print car details from a Pandas Series (a row).
    The .get() method on a Series works just like on a dictionary.
    """
    print(f"\n--- Car ID: {car_series.get('car_id', 'N/A')} ---")
    print(f"  Name: {car_series.get('car_name', 'N/A')} ({car_series.get('brand', 'N/A')} {car_series.get('model', 'N/A')})")
    print(f"  Price: ${car_series.get('selling_price', '0')}")
    print(f"  Status: {str(car_series.get('status', 'N/A')).capitalize()}")
    print(f"  Overall Rating: {car_series.get('rating', 'N/A')}")
    print(f"  Vehicle Age: {car_series.get('vehicle_age', 'N/A')} years")
    print(f"  KM Driven: {car_series.get('km_driven', 'N/A')} km")
    print(f"  Fuel: {car_series.get('fuel_type', 'N/A')}, Transmission: {car_series.get('transmission_type', 'N/A')}")
    print(f"  Showroom ID: {car_series.get('showroom_id', 'N/A')}")
    print("-" * (14 + len(str(car_series.get('car_id', 'N/A')))))

# --- Helper Function: Get Range Input ---
def get_range_input(prompt):
    """
    Takes space-separated lower and upper limits. Returns (min, max) or (None, None).
    """
    user_input = input(prompt).strip()
    if not user_input:
        return (None, None)
    
    try:
        parts = user_input.split()
        if len(parts) == 1:
            lower = float(parts[0])
            upper = float('inf') # Only lower limit provided
        elif len(parts) >= 2:
            lower = float(parts[0])
            upper = float(parts[1])
        else:
             # Should not happen due to stripping, but a fallback
             return (None, None)
            
        return (lower, upper)
    except ValueError:
        print("Invalid number format. Skipping filter.")
        return (None, None)

# --- Menu Option 1: About Us ---
def about_us():
    """Prints information about Drive Hub."""
    print("\n" + "---" * 15)
    print(" Welcome to Drive Hub! ")
    print("We are your one-stop integrated digital vehicle marketplace,")
    print("connecting passionate buyers with trusted showrooms and sellers.")
    print("Our mission is to make your car buying and selling experience")
    print("seamless, transparent, and enjoyable.")
    print("---" * 15)

# --- Menu Option 2: Create Account ---
def create_account():
    """Handles creation of a new Buyer or Showroom account."""
    print("\n--- Create New Account ---")
    choice = input("Are you a Buyer (1) or a Showroom (2)? Enter choice: ")
    
    if choice == '1':
        print("\n Please enter Buyer details:")
        
        all_buyers_df = read_csv_to_df(BUYERS_FILE, BUYER_HEADERS)
        existing_user_ids = set(all_buyers_df['user id'])
        
        name = input("Name: ")
        state = input("State: ")
        age = input("Age: ")
        gender = input("Gender: ")
        contact = input("Contact Number: ")
        email = input("Email Address: ")
        
        user_id = ""
        while True:
            user_id = input("Choose a User ID: ")
            if user_id in existing_user_ids:
                print(f" ERROR: User ID '{user_id}' is already taken. Please choose another.")
            else:
                break
        
        password = input("Choose a Password: ")
        
        data_dict = {
            'user id': user_id, 'name': name, 'state': state, 'age': age, 'gender': gender, 
            'contact number': contact, 'email address': email, 'password': password
        }
        if append_dict_to_csv(BUYERS_FILE, data_dict):
            print(f"\n Success: Buyer account '{user_id}' created.")

    elif choice == '2':
        print("\n🏬 Please enter Showroom details:")
        showroom_id = input("Showroom ID: ")
        showroom_name = input("Showroom Name: ")
        location = input("Location (City, State): ")
        password = input("Choose a Password: ")
        
        data_dict = {
            'showroom_id': showroom_id, 'showroom_name': showroom_name, 
            'location': location, 'password': password
        }
        if append_dict_to_csv(SHOWROOMS_FILE, data_dict):
            print(f"\n Success: Showroom account '{showroom_id}' created.")
    else:
        print(" Invalid choice. Please select 1 or 2.")

# --- Menu Option 3: Login ---
def login_account():
    """
    Handles user login for Buyers or Showrooms.
    Triggers Buyer Menu or Showroom Sub-Menu on successful login.
    """
    print("\n--- Log In to Drive Hub ---")
    choice = input("Are you a Buyer (1) or a Showroom (2)? Enter choice: ")

    if choice == '1':
        user_id = input("Enter User ID: ")
        password = input("Enter Password: ")
        all_buyers_df = read_csv_to_df(BUYERS_FILE, BUYER_HEADERS)
        
        user_mask = (all_buyers_df['user id'] == user_id) & (all_buyers_df['password'] == password)
        user_record = all_buyers_df[user_mask]
        
        if not user_record.empty:
            user_details = user_record.iloc[0]  
            print(f"\n Login successful! Welcome, {user_details.get('name')}!")
            buyer_menu(user_details) # Call the new Buyer Menu
        else:
            print("\n Login failed. Invalid User ID or Password.")

    elif choice == '2':
        showroom_id = input("Enter Showroom ID: ")
        password = input("Enter Password: ")
        all_showrooms_df = read_csv_to_df(SHOWROOMS_FILE, SHOWROOM_HEADERS)
        
        showroom_mask = (all_showrooms_df['showroom_id'] == showroom_id) & (all_showrooms_df['password'] == password)
        showroom_record = all_showrooms_df[showroom_mask]

        if not showroom_record.empty:
            showroom_details = showroom_record.iloc[0]
            print(f"\n Login successful! Welcome, {showroom_details.get('showroom_name')}!")
            showroom_menu(showroom_id)
        else:
            print("\n Login failed. Invalid Showroom ID or Password.")
    else:
        print(" Invalid choice. Please select 1 or 2.")

# --- Menu Option 4: Delete Account ---
def delete_account():
    # ... [Same as original code, no change] ...
    """Deletes a Buyer or Showroom account based on matching credentials."""
    print("\n--- Delete Account ---")
    choice = input("Delete a Buyer (1) or a Showroom (2) account? Enter choice: ")
    
    if choice == '1':
        print("\nTo delete a Buyer account, please confirm details:")
        user_id = input("Enter User ID: ")
        name = input("Enter Name: ")
        password = input("Enter Password: ")
        
        all_buyers_df = read_csv_to_df(BUYERS_FILE, BUYER_HEADERS)
        initial_count = len(all_buyers_df)
        
        # Create a mask for the row to delete
        delete_mask = (all_buyers_df['user id'] == user_id) & \
                      (all_buyers_df['password'] == password) & \
                      (all_buyers_df['name'] == name)
        
        # The '~' operator inverts the mask, keeping everything *except* the row to delete.
        buyers_to_keep_df = all_buyers_df[~delete_mask]
        final_count = len(buyers_to_keep_df)
        
        if final_count < initial_count:
            if write_df_to_csv(BUYERS_FILE, buyers_to_keep_df):
                print("\n Success: Buyer account deleted.")
        else:
            print("\n Failure: No matching buyer account found. Details must match exactly.")

    elif choice == '2':
        print("\nTo delete a Showroom account, please confirm details:")
        showroom_id = input("Enter Showroom ID: ")
        password = input("Enter Password: ")
        
        all_showrooms_df = read_csv_to_df(SHOWROOMS_FILE, SHOWROOM_HEADERS)
        initial_count = len(all_showrooms_df)
        
        delete_mask = (all_showrooms_df['showroom_id'] == showroom_id) & \
                      (all_showrooms_df['password'] == password)
                      
        showrooms_to_keep_df = all_showrooms_df[~delete_mask]
        final_count = len(showrooms_to_keep_df)
            
        if final_count < initial_count:
            if write_df_to_csv(SHOWROOMS_FILE, showrooms_to_keep_df):
                print("\n Success: Showroom account deleted.")
        else:
            print("\n Failure: No matching showroom account found.")
    else:
        print(" Invalid choice. Please select 1 or 2.")

# --- Menu Option 5: Update Account ---
def update_account():
    # ... [Same as original code, no change] ...
    """Updates details for a Buyer or Showroom account after authentication."""
    print("\n--- Update Account Details ---")
    choice = input("Update a Buyer (1) or a Showroom (2) account? Enter choice: ")
    
    user_data_df = None
    headers = None
    filename = None
    auth_mask = None
    id_col = None
    
    if choice == '1':
        headers = BUYER_HEADERS
        filename = BUYERS_FILE
        user_data_df = read_csv_to_df(filename, headers)
        user_id = input("Enter User ID: ")
        password = input("Enter Password: ")
        id_col = 'user id'
        auth_mask = (user_data_df[id_col] == user_id) & (user_data_df['password'] == password)
        
    elif choice == '2':
        headers = SHOWROOM_HEADERS
        filename = SHOWROOMS_FILE
        user_data_df = read_csv_to_df(filename, headers)
        showroom_id = input("Enter Showroom ID: ")
        password = input("Enter Password: ")
        id_col = 'showroom_id'
        auth_mask = (user_data_df[id_col] == showroom_id) & (user_data_df['password'] == password)
        
    else:
        print(" Invalid choice. Please select 1 or 2.")
        return

    # .any() checks if any row matched the mask
    if auth_mask.any():
        # Get the DataFrame index of the user to update
        # .index[0] gets the first (and only) index value from the filtered DataFrame
        user_index = user_data_df[auth_mask].index[0]
        
        if choice == '1':
              print(f"\n Welcome, {user_data_df.loc[user_index, 'name']}!")
        else:
              print(f"\n Welcome, {user_data_df.loc[user_index, 'showroom_name']}!")

        while True:
            print("\nWhich detail do you want to modify?")
            if choice == '1':
                print("1. Name\n2. State\n3. Age\n4. Gender\n5. Contact Number\n6. Email Address\n7. Password")
                print("(Enter any other key to finish updating)")
                
                update_choice = input("Your choice: ")
                # Use .loc[index, column] to set the new value directly in the DataFrame
                if update_choice == '1': user_data_df.loc[user_index, 'name'] = input("Enter new Name: ")
                elif update_choice == '2': user_data_df.loc[user_index, 'state'] = input("Enter new State: ")
                elif update_choice == '3': user_data_df.loc[user_index, 'age'] = input("Enter new Age: ")
                elif update_choice == '4': user_data_df.loc[user_index, 'gender'] = input("Enter new Gender: ")
                elif update_choice == '5': user_data_df.loc[user_index, 'contact number'] = input("Enter new Contact Number: ")
                elif update_choice == '6': user_data_df.loc[user_index, 'email address'] = input("Enter new Email Address: ")
                elif update_choice == '7': user_data_df.loc[user_index, 'password'] = input("Enter new Password: ")
                else: break
            
            elif choice == '2':
                print("1. Showroom Name\n2. Location\n3. Password")
                print("(Enter any other key to finish updating)")

                update_choice = input("Your choice: ")
                if update_choice == '1': user_data_df.loc[user_index, 'showroom_name'] = input("Enter new Showroom Name: ")
                elif update_choice == '2': user_data_df.loc[user_index, 'location'] = input("Enter new Location: ")
                elif update_choice == '3': user_data_df.loc[user_index, 'password'] = input("Enter new Password: ")
                else: break

        # Save the modified DataFrame back to the file
        if write_df_to_csv(filename, user_data_df):
            print("\n Success: Account details updated.")
    else:
        print("\n Failure: Authentication failed. Invalid ID or Password.")

# --- Menu Option 6: Give Feedback (Modified to use SQLite) ---
def give_feedback():
    """Saves user feedback and rating to the SQL database."""
    print("\n--- Give Feedback ---")
    
    # We now prompt for both ID types for the feedback record's fields
    buyer_id = input("Enter your Buyer ID (or 'N/A' if you are a Showroom): ")
    name = input("Enter your Name: ")
    showroom_id = input("Enter the Showroom ID you are rating: ")
    
    rating = 0
    while True:
        try:
            rating_input = input("Enter rating (1-5): ")
            rating = int(rating_input)
            if 1 <= rating <= 5: break
            else: print(" Invalid rating. Please enter a number between 1 and 5.")
        except ValueError:
            print(" Invalid input. Please enter a valid number (1-5).")
            
    feedback_text = input("Why do you think so? (Please write your feedback): ")
    
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Insert the data into the feedbacks table
        cursor.execute('''
            INSERT INTO feedbacks (buyer_id, name, rating, showroom_id, feedback)
            VALUES (?, ?, ?, ?, ?)
        ''', (buyer_id, name, rating, showroom_id, feedback_text))
        
        conn.commit()
        conn.close()
        print("\n Success: Thank you for your feedback! Saved to SQL database.")
    except sqlite3.Error as e:
        print(f"\n ERROR: Could not save feedback to database. Reason: {e}")

# --- Buyer Menu Functions ---

def browse_cars():
    """
    Prompts buyer for requirements, filters cars.csv, and displays results
    sorted by rating (descending).
    """
    print("\n--- Browse Available Cars ---")
    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    
    # 1. Filter for only AVAILABLE cars first
    available_cars_df = all_cars_df[all_cars_df['status'].str.lower() == 'available'].copy()
    
    if available_cars_df.empty:
        print("No cars are currently listed as available.")
        return
        
    print("\n-- Enter Filtering Requirements --")
    print(" (Enter lower and upper limits separated by a space, or press Enter to skip a filter)")
    
    # --- Numeric Range Inputs ---
    
    # Coerce to numeric, errors='coerce' turns non-numeric values into NaN
    available_cars_df['vehicle_age'] = pd.to_numeric(available_cars_df['vehicle_age'], errors='coerce')
    available_cars_df['km_driven'] = pd.to_numeric(available_cars_df['km_driven'], errors='coerce')
    available_cars_df['selling_price'] = pd.to_numeric(available_cars_df['selling_price'], errors='coerce')

    # Parse numerical parts of string columns. Use .str.extract to get the number.
    available_cars_df['mileage_val'] = available_cars_df['mileage'].str.extract(r'(\d+\.?\d*)').astype(float, errors='ignore')
    available_cars_df['max_power_val'] = available_cars_df['max_power'].str.extract(r'(\d+\.?\d*)').astype(float, errors='ignore')
    available_cars_df['engine_val'] = available_cars_df['engine'].str.extract(r'(\d+)').astype(float, errors='ignore')

    
    # Collect filters
    filters = []

    # Helper function for range filters
    def apply_range_filter(df, column, prompt):
        lower, upper = get_range_input(prompt)
        if lower is not None:
            # Create a boolean mask for the range
            range_mask = (df[column] >= lower) & (df[column] <= upper)
            # Add mask to the list of filters
            filters.append(range_mask)

    # 1. Vehicle Age
    apply_range_filter(available_cars_df, 'vehicle_age', "Vehicle Age (min max years): ")

    # 2. KM Driven
    apply_range_filter(available_cars_df, 'km_driven', "KM Driven (min max km): ")

    # 3. Mileage
    apply_range_filter(available_cars_df, 'mileage_val', "Mileage (min max kmpl): ")

    # 4. Max Power
    apply_range_filter(available_cars_df, 'max_power_val', "Max Power (min max bhp): ")

    # 5. Engine
    apply_range_filter(available_cars_df, 'engine_val', "Engine (min max CC): ")

    # 6. Selling Price
    apply_range_filter(available_cars_df, 'selling_price', "Selling Price (min max $): ")
    
    # --- Categorical Inputs ---
    
    # 7. Seats (Single integer values 5/7/8)
    seats_input = input("Number of Seats (5/7/8, or Enter for all): ").strip()
    if seats_input and seats_input in ['5', '7', '8']:
        filters.append(available_cars_df['seats'] == seats_input)

    # 8. Transmission (M/A for manual or automatic)
    trans_input = input("Transmission (M/A, or Enter for all): ").strip().upper()
    if trans_input == 'M':
        filters.append(available_cars_df['transmission_type'].str.lower() == 'manual')
    elif trans_input == 'A':
        filters.append(available_cars_df['transmission_type'].str.lower() == 'automatic')
        
    # 9. Fuel Type (P/D/C for petrol diesel or cng)
    fuel_input = input("Fuel Type (P/D/C, or Enter for all): ").strip().upper()
    if fuel_input == 'P':
        filters.append(available_cars_df['fuel_type'].str.lower() == 'petrol')
    elif fuel_input == 'D':
        filters.append(available_cars_df['fuel_type'].str.lower() == 'diesel')
    elif fuel_input == 'C':
        filters.append(available_cars_df['fuel_type'].str.lower() == 'cng')
        
    # --- Apply Filters ---
    
    if filters:
        # Combine all masks using the logical AND operator (&)
        combined_mask = filters[0]
        for mask in filters[1:]:
            combined_mask = combined_mask & mask
        
        filtered_results_df = available_cars_df[combined_mask]
    else:
        # No filters applied, show all available cars
        filtered_results_df = available_cars_df


    if filtered_results_df.empty:
        print("\n No cars found matching your criteria.")
    else:
        # Sort by rating in decreasing order
        filtered_results_df = filtered_results_df.sort_values(by='rating', ascending=False)
        
        print(f"\nFound {len(filtered_results_df)} car(s) matching your requirements, sorted by rating:")
        
        # Display results
        for index, car_series in filtered_results_df.iterrows():
            print_car_details(car_series)

def buyer_menu(user_details):
    """Displays the sub-menu for a logged-in buyer."""
    while True:
        print(f"\n--- Buyer Menu (Welcome, {user_details.get('name')}) ---")
        print("1. Browse and Buy a Car")
        print("0. Log Out (Return to Main Menu)")
        
        choice = input("Enter choice (0-1): ")
        
        if choice == '1':
            browse_cars()
        elif choice == '0':
            print("\nLogging out from buyer menu...")
            break
        else:
            print(" Invalid choice. Please select 0 or 1.")
        
        input("\n...Press Enter to continue...")

# --- Showroom Sub-Menu Functions ---

# --- calculate_car_rating remains the same (with the previous correction) ---
def calculate_car_rating(transmission, age_str, km_str, fuel, price_str, seats_str, mileage_str, engine_str, power_str):
    """Calculates a car's rating based on specified criteria."""
    total_rating = 0
    
    # 1. Transmission
    if transmission.lower() == 'automatic':
        total_rating += 2
    elif transmission.lower() == 'manual':
        total_rating += 1
    
    # 2. Vehicle Age
    try:
        age = int(age_str)
        total_rating += max(0, 30 - age)
    except ValueError:
        pass # Add 0 if invalid input

    # 3. KM Driven
    try:
        km = int(km_str)
        if 0 <= km <= 100000: total_rating += 6
        elif 100001 <= km <= 400000: total_rating += 5
        elif 400001 <= km <= 1000000: total_rating += 4
        elif 1000001 <= km <= 2000000: total_rating += 3
        elif 2000001 <= km <= 3000000: total_rating += 2
        elif 3000001 <= km <= 4000000: total_rating += 1
    except ValueError:
        pass

    # 4. Fuel Type
    fuel_lower = fuel.lower()
    if fuel_lower == 'petrol': total_rating += 3
    elif fuel_lower == 'cng': total_rating += 2
    elif fuel_lower == 'diesel': total_rating += 1

    # 5. Selling Price
    try:
        price = int(price_str)
        if 0 <= price <= 500000: total_rating += 10
        elif 500001 <= price <= 1000000: total_rating += 8
        elif 1000001 <= price <= 2000000: total_rating += 6
        elif 2000001 <= price <= 4000000: total_rating += 4 
        elif 4000001 <= price <= 6000000: total_rating += 3
        elif 6000001 <= price <= 10000000: total_rating += 2
        elif 10000001 <= price <= 50000000: total_rating += 1
    except ValueError:
        pass

    # 6. Seats
    try:
        seats = int(seats_str)
        if seats == 5: total_rating += 6
        elif seats == 7: total_rating += 4
        elif seats == 8: total_rating += 2
    except ValueError:
        pass

    # 7. Mileage (User inputs "18 kmpl", need to parse)
    try:
        mileage_val_str = mileage_str.split()[0]
        mileage = float(mileage_val_str)
        if 0 <= mileage <= 10: total_rating += 1
        elif 10.01 <= mileage <= 20: total_rating += 2
        elif 20.01 <= mileage <= 30: total_rating += 3
        elif 30.01 <= mileage <= 40: total_rating += 4
    except (ValueError, IndexError):
        pass

    # 8. Engine (User inputs "1248 CC", need to parse)
    try:
        engine_val_str = engine_str.split()[0]
        engine_cc = int(engine_val_str)
        if 1000 <= engine_cc <= 2000: total_rating += 1
        elif 2001 <= engine_cc <= 3000: total_rating += 2
        elif 3001 <= engine_cc <= 4000: total_rating += 3
        elif 4001 <= engine_cc <= 5000: total_rating += 4
        elif 5001 <= engine_cc <= 6000: total_rating += 5
        elif 6001 <= engine_cc <= 7000: total_rating += 6
    except (ValueError, IndexError):
        pass

    # 9. Max Power (User inputs "74 bhp", need to parse)
    try:
        power_val_str = power_str.split()[0]
        power = float(power_val_str)
        if 0 <= power <= 100: total_rating += 1
        elif 100.01 <= power <= 200: total_rating += 2
        elif 200.01 <= power <= 300: total_rating += 3
        elif 300.01 <= power <= 400: total_rating += 4
        elif 400.01 <= power <= 500: total_rating += 5
        elif 500.01 <= power <= 600: total_rating += 6
        elif 600.01 <= power <= 700: total_rating += 7
    except (ValueError, IndexError):
        pass

    return total_rating


def see_car_details(showroom_id):
    # ... [Same as original code, no change] ...
    """Sub-menu 1: Showroom views its cars using Pandas filtering."""
    print("\n--- See Car Details ---")
    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    
    # Filter for cars belonging to this showroom *first*
    my_cars_df = all_cars_df[all_cars_df['showroom_id'] == showroom_id]
    
    if my_cars_df.empty:
        print(f"No cars found for your showroom (ID: {showroom_id}).")
        print("Try adding a car first.")
        return

    print("1. View Available Cars")
    print("2. View Sold Cars")
    print("3. View All My Cars")
    print("4. Find Specific Car by ID")
    choice = input("Enter choice (1-4): ")

    found_cars_df = pd.DataFrame(columns=CAR_HEADERS) # Start with an empty DF
    if choice == '1':
        found_cars_df = my_cars_df[my_cars_df['status'].str.lower() == 'available']
    elif choice == '2':
        found_cars_df = my_cars_df[my_cars_df['status'].str.lower() == 'sold']
    elif choice == '3':
        found_cars_df = my_cars_df
    elif choice == '4':
        car_id = input("Enter Car ID to find: ")
        found_cars_df = my_cars_df[my_cars_df['car_id'] == car_id]
    else:
        print(" Invalid choice.")
        return

    if found_cars_df.empty:
        print("\nNo cars found matching your criteria.")
    else:
        print(f"\nFound {len(found_cars_df)} car(s):")
        # .iterrows() loops through the DataFrame row by row
        # 'car_series' is a Pandas Series object, which works like a dict
        for index, car_series in found_cars_df.iterrows():
            print_car_details(car_series)

def add_car_details(showroom_id):
    # ... [Same as original code, no change] ...
    """Sub-menu 2: Showroom adds a new car."""
    print("\n--- Add New Car Details ---")
    
    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    existing_car_ids = set(all_cars_df['car_id'])
    
    car_id = f"car_{random.randint(10000, 99999)}"
    while car_id in existing_car_ids:
        print(f"Generated ID {car_id} already exists. Generating a new one...")
        car_id = f"car_{random.randint(10000, 99999)}"
    
    print(f"Your new unique Car ID is: {car_id}")

    new_index = 0
    if not all_cars_df.empty:
        # Get max index from 'index' column, convert to numeric just in case
        new_index = pd.to_numeric(all_cars_df['index'], errors='coerce').max() + 1
    
    print(f"Assigning new file index: {int(new_index)}")

    car_name = input("Car Name (e.g., 'Swift VDI'): ")
    brand = input("Brand (e.g., 'Maruti'): ")
    model = input("Model (e.g., '2019'): ")
    vehicle_age = input("Vehicle Age (years): ")
    km_driven = input("KM Driven: ")
    fuel_type = input("Fuel Type (Petrol/Diesel/CNG): ")
    transmission_type = input("Transmission Type (Manual/Automatic): ")
    mileage = input("Mileage (e.g., '18 kmpl'): ")
    engine = input("Engine (e.g., '1248 CC'): ")
    max_power = input("Max Power (e.g., '74 bhp'): ")
    seats = input("Seats (e.g., '5'): ")
    selling_price = input("Selling Price (e.g., '500000'): ")
    
    status = ""
    while status not in ['available', 'sold']:
        status = input("Status (available/sold): ").lower()
        if status not in ['available', 'sold']:
            print("Invalid status. Please enter 'available' or 'sold'.")
    
    rating = calculate_car_rating(
        transmission_type, vehicle_age, km_driven, fuel_type, selling_price,
        seats, mileage, engine, max_power
    )
    print(f"--- This car's calculated rating is: {rating} ---")

    # Create a dictionary to append
    data_dict = {
        'index': int(new_index), 'car_name': car_name, 'brand': brand, 'model': model,
        'vehicle_age': vehicle_age, 'km_driven': km_driven, 'fuel_type': fuel_type,
        'transmission_type': transmission_type, 'mileage': mileage, 'engine': engine,
        'max_power': max_power, 'seats': seats, 'selling_price': selling_price,
        'showroom_id': showroom_id, 'status': status, 'rating': rating, 'car_id': car_id
    }
    
    if append_dict_to_csv(LINKED_CAR_DATA_FILE, data_dict):
        print(f" Success: Car {car_id} ({car_name}) added to your inventory.")

def modify_car_details(showroom_id):
    # ... [Same as original code, no change] ...
    """Sub-menu 3: Showroom modifies an existing car using .loc."""
    print("\n--- Modify Car Details ---")
    car_id = input("Enter the Car ID to modify: ")

    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    
    # Find the car
    car_mask = (all_cars_df['car_id'] == car_id) & (all_cars_df['showroom_id'] == showroom_id)
    
    if not car_mask.any():
        print(" Error: Car ID not found or does not belong to your showroom.")
        return

    # Get the DataFrame index (e.g., 5) of the car to update
    car_index = all_cars_df[car_mask].index[0]

    print("Found car. Current details:")
    print_car_details(all_cars_df.loc[car_index]) # Print the Series at that index
    print("Note: Modifying details will re-calculate the car's rating.")

    # Get a *copy* of the car data to check for changes
    car_data = all_cars_df.loc[car_index].copy()

    while True:
        print("\nWhat do you want to modify?")
        print("1. Vehicle Age")
        print("2. KM Driven")
        print("3. Selling Price")
        print("4. Status (available/sold)")
        print("(Enter any other key to finish)")
        
        choice = input("Your choice: ")
        
        # Update the temporary 'car_data' Series
        if choice == '1':
            car_data['vehicle_age'] = input(f"Enter new Vehicle Age (current: {car_data['vehicle_age']}): ")
        elif choice == '2':
            car_data['km_driven'] = input(f"Enter new KM Driven (current: {car_data['km_driven']}): ")
        elif choice == '3':
            car_data['selling_price'] = input(f"Enter new Selling Price (current: {car_data['selling_price']}): ")
        elif choice == '4':
            new_status = input(f"Enter new Status (current: {car_data['status']}): ").lower()
            if new_status in ['available', 'sold']:
                car_data['status'] = new_status
            else:
                print("Invalid status. Not changed.")
        else:
            break

    # Re-calculate rating based on the modified data
    new_rating = calculate_car_rating(
        car_data.get('transmission_type'), str(car_data.get('vehicle_age')),
        str(car_data.get('km_driven')), car_data.get('fuel_type'),
        str(car_data.get('selling_price')), str(car_data.get('seats')),
        car_data.get('mileage'), car_data.get('engine'),
        car_data.get('max_power')
    )
    car_data['rating'] = new_rating # Update rating in our temporary Series
    print(f"--- This car's new calculated rating is: {new_rating} ---")

    # Now, set the entire updated Series back into the main DataFrame
    all_cars_df.loc[car_index] = car_data
    
    if write_df_to_csv(LINKED_CAR_DATA_FILE, all_cars_df):
        print(f" Success: Car {car_id} has been updated.")
    else:
        print(f" Error: Failed to save updates for Car {car_id}.")

def delete_car_details(showroom_id):
    # ... [Same as original code, no change] ...
    """Sub-menu 4: Showroom deletes a car from its inventory."""
    print("\n--- Delete Car Details ---")
    car_id = input("Enter the Car ID to delete: ")

    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    initial_count = len(all_cars_df)
    
    # Mask for the car to delete
    delete_mask = (all_cars_df['car_id'] == car_id) & (all_cars_df['showroom_id'] == showroom_id)

    if not delete_mask.any():
        print(" Error: Car ID not found or does not belong to your showroom.")
        return
    
    # Use the inverted mask '~' to keep all other cars
    cars_to_keep_df = all_cars_df[~delete_mask]
    
    if write_df_to_csv(LINKED_CAR_DATA_FILE, cars_to_keep_df):
        print(f" Success: Car {car_id} has been deleted from your inventory.")
    else:
        print(f" Error: Failed to save updates after deleting Car {car_id}.")

# --- Showroom Statistics Function (New) ---
def show_showroom_statistics(showroom_id):
    """
    Sub-menu 5: Calculates and displays statistics for sold and unsold cars
    using Pandas aggregation.
    """
    print(f"\n--- Showroom Statistics for ID: {showroom_id} ---")
    
    all_cars_df = read_csv_to_df(LINKED_CAR_DATA_FILE, CAR_HEADERS)
    
    # Filter cars belonging to this showroom
    my_cars_df = all_cars_df[all_cars_df['showroom_id'] == showroom_id].copy()
    
    if my_cars_df.empty:
        print("No cars found in your inventory to calculate statistics.")
        return

    # Ensure selling_price is numeric for calculation
    my_cars_df['selling_price'] = pd.to_numeric(my_cars_df['selling_price'], errors='coerce')
    
    # Separate sold and unsold (available) cars
    sold_cars_df = my_cars_df.loc[my_cars_df['status'].str.lower() == 'sold']
    unsold_cars_df = my_cars_df.loc[my_cars_df['status'].str.lower() == 'available']
    
    # --- Statistics for SOLD Cars ---
    total_earnings = sold_cars_df['selling_price'].sum()
    avg_price_sold = sold_cars_df['selling_price'].mean()
    median_price_sold = sold_cars_df['selling_price'].median()
    
    print("\n-- Sold Car Financials (Pandas Aggregation) --")
    print(f"1. Total Earnings (Total Price of Sold Cars): ${total_earnings:,.2f}")
    print(f"2. Average Price of Cars Sold: ${avg_price_sold:,.2f}" if not sold_cars_df.empty else "   No sold cars to calculate average.")
    print(f"3. Median Price of Cars Sold: ${median_price_sold:,.2f}" if not sold_cars_df.empty else "   No sold cars to calculate median.")

    # --- Statistics for UNSOLD Cars (Total Assets) ---
    total_assets = unsold_cars_df['selling_price'].sum()
    avg_price_unsold = unsold_cars_df['selling_price'].mean()
    median_price_unsold = unsold_cars_df['selling_price'].median()

    print("\n-- Unsold Car Financials (Total Assets) --")
    print(f"4. Total Assets (Total Price of Unsold Cars): ${total_assets:,.2f}")
    print(f"5. Average Price of Cars Unsold: ${avg_price_unsold:,.2f}" if not unsold_cars_df.empty else "   No unsold cars to calculate average.")
    print(f"6. Median Price of Cars Unsold: ${median_price_unsold:,.2f}" if not unsold_cars_df.empty else "   No unsold cars to calculate median.")


# --- Showroom Main Menu (Modified) ---
def showroom_menu(showroom_id):
    """Displays the sub-menu for a logged-in showroom."""
    while True:
        print(f"\n--- Showroom Menu (Logged in as: {showroom_id}) ---")
        print("1. See Car Details")
        print("2. Add Car Details")
        print("3. Modify Car Details")
        print("4. Delete Car Details")
        print("5. Your Statistics") # New Option!
        print("0. Log Out (Return to Main Menu)")
        
        choice = input("Enter choice (0-5): ")
        
        if choice == '1':
            see_car_details(showroom_id)
        elif choice == '2':
            add_car_details(showroom_id)
        elif choice == '3':
            modify_car_details(showroom_id)
        elif choice == '4':
            delete_car_details(showroom_id)
        elif choice == '5':
            show_showroom_statistics(showroom_id) # Call the new function
        elif choice == '0':
            print("\nLogging out from showroom menu...")
            break
        else:
            print(" Invalid choice. Please select 0-5.")
        
        input("\n...Press Enter to continue...")

# --- Main Menu Function ---
def main_menu():
    """Displays the main menu and handles user navigation."""
    
    while True:
        print("\n" + "="*50)
        print("     Welcome to Drive Hub: The Digital Vehicle Market    ")
        print("="*50)
        print("1. Know About Us")
        print("2. New to Drive Hub? Create Account")
        print("3. Buy a Car / Sell a Car")
        print("4. Delete Account")
        print("5. Update Account")
        print("6. Give Feedback")
        print("7. Exit Drive Hub")
        print("-" * 50)
        
        choice = input("Please enter your choice (1-7): ")
        
        if choice == '1':
            about_us()
        elif choice == '2':
            create_account()
        elif choice == '3':
            login_account()
        elif choice == '4':
            delete_account()
        elif choice == '5':
            update_account()
        elif choice == '6':
            give_feedback()
        elif choice == '7':
            print("\nThank you for using Drive Hub. Goodbye! ")
            sys.exit()
        else:
            print("\n Invalid choice. Please select a number from 1 to 7.")
            
        input("\n...Press Enter to continue...")

# --- Start the Program ---
if __name__ == "__main__":
    main_menu()

