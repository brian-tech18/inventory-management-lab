# We import the built-in sys module to handle neat application terminal exits.
import sys
# We import the requests package to let our terminal send HTTP requests to Flask.
import requests

# We define the root address location pointing directly to our local Flask instance.
BASE_SERVER_URL = "http://127.0.0.1:5000"

# This helper prints out our main navigation panel screen choices.
def print_navigation_menu():
    print("\n" + "="*45)
    print("      INVENTORY PORTAL MANAGEMENT SYSTEM   ")
    print("="*45)
    print("1. View Full Inventory Items")
    print("2. Add a Brand New Product")
    print("3. Update Product Prices or Stock Levels")
    print("4. Remove a Product from Records")
    print("5. Search Live Product via OpenFoodFacts API")
    print("6. Exit Administrator Console")
    print("="*45)

# This function calls our GET /inventory route to print current stocks.
def run_view_inventory_action():
    print("\n[Action]: Fetching records from local backend...")
    try:
        api_response = requests.get(f"{BASE_SERVER_URL}/inventory")
        data_records = api_response.json()
        
        if not data_records:
            print("-> The stock directory currently holds zero items.")
            return
            
        for item in data_records:
            print(f"\nID Index: {item['id']}")
            print(f"Product Title: {item['product']['product_name']}")
            print(f"Brand Vendor: {item['product']['brands']}")
            print(f"Ingredients text: {item['product']['ingredients_text']}")
            print(f"Retail Price: KSH {item['product']['price']:.2f}")
            print(f"Available Stock: {item['product']['stock']} units")
            print("-" * 35)
    except Exception as network_error:
        print(f"[Network Error]: Cannot link with local server: {network_error}")

# This function collects terminal user string variables to issue a POST request.
def run_add_product_action():
    print("\n[Action]: Initiating New Stock Addition...")
    name = input("Enter product item name: ").strip()
    brand = input("Enter brand name: ").strip()
    ingredients = input("Enter ingredients text details: ").strip()
    price_input = input("Enter product pricing (KSH): ").strip()
    stock_input = input("Enter initial stock count: ").strip()
    
    if not name:
        print("[Input Error]: Product name cannot be left blank.")
        return
        
    json_payload = {
        "product": {
            "product_name": name,
            "brands": brand if brand else "Generic Brand",
            "ingredients_text": ingredients if ingredients else "None listed",
            "price": float(price_input) if price_input else 0.0,
            "stock": int(stock_input) if stock_input else 0
        }
    }
    
    try:
        api_response = requests.post(f"{BASE_SERVER_URL}/inventory", json=json_payload)
        if api_response.status_code == 201:
            print(f"\n[Success]: Item generated with ID number: {api_response.json()['id']}")
        else:
            print(f"\n[Server Rejection]: {api_response.status_code} - {api_response.json().get('error')}")
    except Exception as network_error:
        print(f"[Network Error]: Transmit action failed: {network_error}")

# This function collects fields to issue a PATCH request to our backend server.
def run_edit_product_action():
    print("\n[Action]: Launching Product Update Routine...")
    try:
        id_input = input("Enter the ID of the product to update: ").strip()
        target_id = int(id_input)
    except ValueError:
        print("[Input Error]: Target ID selection must be a simple integer.")
        return
        
    print("\n(Press Enter to leave a field unchanged)")
    updated_name = input("Enter new product name: ").strip()
    updated_brand = input("Enter new brand name: ").strip()
    updated_price = input("Enter new product price (KSH): ").strip()
    updated_stock = input("Enter new stock level quantity: ").strip()
    
    nested_fields = {}
    if updated_name:
        nested_fields["product_name"] = updated_name
    if updated_brand:
        nested_fields["brands"] = updated_brand
    if updated_price:
        nested_fields["price"] = float(updated_price)
    if updated_stock:
        nested_fields["stock"] = int(updated_stock)
        
    json_payload = {"product": nested_fields}
    
    try:
        api_response = requests.patch(f"{BASE_SERVER_URL}/inventory/{target_id}", json=json_payload)
        if api_response.status_code == 200:
            print("\n[Success]: Target item attributes modified successfully on database!")
        else:
            print(f"\n[Server Rejection]: Code {api_response.status_code}")
    except Exception as network_error:
        print(f"[Network Error]: Operation timeline failed: {network_error}")

# This function contacts the server via DELETE to drop an item out of memory arrays.
def run_delete_product_action():
    print("\n[Action]: Initializing Deletion Clearance Sequence...")
    try:
        id_input = input("Enter the unique ID of the product to delete: ").strip()
        target_id = int(id_input)
    except ValueError:
        print("[Input Error]: Target reference must be an integer value.")
        return
        
    try:
        api_response = requests.delete(f"{BASE_SERVER_URL}/inventory/{target_id}")
        if api_response.status_code == 200:
            print(f"\n[Success]: Item {target_id} has been dropped from database records.")
        else:
            print(f"\n[Server Rejection]: Code {api_response.status_code}")
    except Exception as network_error:
        print(f"[Network Error]: Unable to transmit deletion block: {network_error}")

# This function handles querying our real-time external data lookup gateway.
# We chose to print out the information details onto the console so the administrator
# can read it and manually decide if they want to build an entry using Option 2.
def run_external_lookup_action():
    print("\n[Action]: Connecting to Live OpenFoodFacts Global Registry...")
    search_keyword = input("Enter product name or keyword to query: ").strip()
    
    if not search_keyword:
        return
        
    try:
        query_arguments = {"query": search_keyword}
        api_response = requests.get(f"{BASE_SERVER_URL}/external/fetch", params=query_arguments)
        
        if api_response.status_code == 200:
            product_block = api_response.json().get("product", {})
            print("\n" + "*"*40)
            print("     LIVE WORLD FOOD DATA SEARCH MATCH    ")
            print("*"*40)
            print(f"Product Identity: {product_block.get('product_name')}")
            print(f"Registered Brand: {product_block.get('brands')}")
            print(f"Ingredients List: {product_block.get('ingredients_text')}")
            print("*"*40)
            print("[Info]: Search successfully completed. Entry was reviewed cleanly on console terminal.")
    except Exception as network_error:
        print(f"[Network Error]: Lookup channel dropped: {network_error}")

# Main core operation controller runtime menu loops block.
def start_main_application_loop():
    while True:
        print_navigation_menu()
        operator_choice = input("Select choice option (1-6): ").strip()
        
        if operator_choice == "1":
            run_view_inventory_action()
        elif operator_choice == "2":
            run_add_product_action()
        elif operator_choice == "3":
            run_edit_product_action()
        elif operator_choice == "4":
            run_delete_product_action()
        elif operator_choice == "5":
            run_external_lookup_action()
        elif operator_choice == "6":
            print("\n[Shutting Down]: Exiting Admin Console. Goodbye, Khalid!\n")
            sys.exit(0)
        else:
            print("[Invalid Input]: Option reference choice out of range.")

if __name__ == "__main__":
    start_main_application_loop()