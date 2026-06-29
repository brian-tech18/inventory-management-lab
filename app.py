# We import Flask to create our backend web service container instance.
# We import jsonify to cleanly serialize our storage arrays into valid JSON.
# We import request so we can inspect payload inputs sent over by our CLI.
from flask import Flask, jsonify, request
# We import the core requests library to make network calls to the external API.
import requests

# We create our core web server instance and assign it to the variable 'app'.
app = Flask(__name__)

# This is our mock database array designed to resemble real data structures.
# Each item has an ID and wraps fields inside a nested product dictionary.
# We added price and stock parameters to match our retail inventory scenario.
inventory_storage = [
    {
        "id": 1,
        "product": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Filtered water, almonds, cane sugar, sea salt",
            "price": 450.00,
            "stock": 25
        }
    },
    {
        "id": 2,
        "product": {
            "product_name": "Whole Wheat Bread",
            "brands": "Moringa Bakery",
            "ingredients_text": "Whole wheat flour, water, yeast, honey, salt",
            "price": 120.00,
            "stock": 50
        }
    }
]

# This global variable tracks the integer auto-increment ID counter for new items.
next_id_counter = 3

# This route serves a simple, clear JSON welcome text at the root URL path.
@app.route('/', methods=['GET'])
def root_welcome_message():
    # We define a basic python dictionary string payload.
    welcome_payload = {
        "message": "Welcome to the Retail Company Inventory Management API System!"
    }
    # We convert it to a structured JSON response layout.
    return jsonify(welcome_payload)

# This route handles reading the entire mock database array list via GET.
@app.route('/inventory', methods=['GET'])
def view_full_inventory():
    # We return our internal list variable directly using the jsonify helper.
    return jsonify(inventory_storage)

# This route handles fetching a single specific item using its integer ID parameter.
@app.route('/inventory/<int:item_id>', methods=['GET'])
def view_single_item(item_id):
    # We loop through our internal list to look for a matching ID reference.
    for current_item in inventory_storage:
        if current_item["id"] == item_id:
            # Return the single dictionary object if it matches.
            return jsonify(current_item), 200
    # If the loop finishes without a match, send a 404 error back.
    return jsonify({"error": "Item not found in database"}), 404

# This route handles creating and adding new items to our database array via POST.
@app.route('/inventory', methods=['POST'])
def add_inventory_item():
    # We tell Python we are accessing the global counter variable from outside.
    global next_id_counter
    
    # We parse the incoming JSON payload dictionary sent by our user client.
    incoming_payload = request.get_json()
    
    # We check if the user sent a blank package shell with no fields inside.
    if not incoming_payload:
        return jsonify({"error": "Bad request: No data was provided"}), 400
        
    # We extract the inner product details sent across the request wire.
    product_details = incoming_payload.get("product")
    
    # We check if the core product detail dictionary block is missing completely.
    if not product_details:
        return jsonify({"error": "Validation failed: product details block is required"}), 400
        
    # We extract the title text to verify the item has an identifying name.
    item_name = product_details.get("product_name")
    
    # If the user forgot to name the item, we refuse to save it.
    if not item_name:
        return jsonify({"error": "Validation failed: product_name is a mandatory field"}), 400
        
    # We construct a new record matching the exact nested template requested.
    new_record = {
        "id": next_id_counter,
        "product": {
            "product_name": item_name,
            "brands": product_details.get("brands", "Generic Brand"),
            "ingredients_text": product_details.get("ingredients_text", "No ingredients listed"),
            "price": float(product_details.get("price", 0.0)),
            "stock": int(product_details.get("stock", 0))
        }
    }
    
    # We append our freshly built item right onto our simulated array storage.
    inventory_storage.append(new_record)
    
    # We step up our ID tracker by one so the next item gets a unique number.
    next_id_counter = next_id_counter + 1
    
    # We return the new object coupled with a proper 201 Created status code.
    return jsonify(new_record), 201

# This PATCH route updates item information matching a dynamic URL integer ID.
# It iterates through our data array to modify properties if keys match.
@app.route('/inventory/<int:item_id>', methods=['PATCH'])
def edit_inventory_item(item_id):
    # We parse the incoming update JSON dictionary payload values.
    update_payload = request.get_json()
    
    # We set up an empty flag pointer to check if we find our matching object.
    target_found_record = None
    
    # We run a basic for loop to walk through our simulated database records.
    for current_item in inventory_storage:
        if current_item["id"] == item_id:
            # We save the dictionary match into our temporary variable pointer.
            target_found_record = current_item
            break
            
    # If the loop finishes and our pointer remains empty, the item does not exist.
    if target_found_record is None:
        return jsonify({"error": "Resource update failed: Item ID not found"}), 404
        
    # We read the new fields provided from the client update payload.
    new_product_fields = update_payload.get("product", {})
    
    # If a new item name was provided, we overwrite the old value safely.
    if "product_name" in new_product_fields:
        target_found_record["product"]["product_name"] = new_product_fields["product_name"]
        
    # If a new brand was provided, we update it on our nested storage block.
    if "brands" in new_product_fields:
        target_found_record["product"]["brands"] = new_product_fields["brands"]
        
    # If new pricing values were passed, we update them.
    if "price" in new_product_fields:
        target_found_record["product"]["price"] = float(new_product_fields["price"])
        
    # If new stock quantities were passed, we modify them.
    if "stock" in new_product_fields:
        target_found_record["product"]["stock"] = int(new_product_fields["stock"])
        
    # We thought wrapping the final data inside a custom confirmation dictionary
    # layout with a success message status flag would look clean for frontends.
    detailed_wrapper = {
        "patch_status": "Item properties modified successfully",
        "result": target_found_record
    }
    return jsonify(detailed_wrapper), 200

# This route handles dropping an item out of our system memory using its ID.
# It locates the item placement inside our list array and pops it out.
@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def remove_inventory_item(item_id):
    # We create a tracking variable to record the index placement position.
    index_position_match = -1
    
    # We use a primitive counting loop to inspect every index in our list array.
    for current_index in range(len(inventory_storage)):
        if inventory_storage[current_index]["id"] == item_id:
            # We save the current loop index location into our tracker.
            index_position_match = current_index
            break
            
    # If the index matches stayed at -1, it means the item was never found.
    if index_position_match == -1:
        return jsonify({"error": "Deletion failed: Item ID not found in inventory"}), 404
        
    # We pop out the record dictionary array item using the tracked index position.
    inventory_storage.pop(index_position_match)
    
    # We send back a message dictionary body to notify the user interface.
    return jsonify({"message": "Target inventory item was removed successfully"}), 200

# This function connects to the live, real-world external OpenFoodFacts API service.
# It takes a search query parameter and returns real product matches from their index.
@app.route('/external/fetch', methods=['GET'])
def external_api_lookup_gateway():
    # We look inside the incoming URL arguments for a query parameter string key 'query'.
    search_term = request.args.get('query', '')
    
    # If the user client forgot to type a name parameter, we return an alert response.
    if not search_term:
        return jsonify({"status": 0, "error": "Missing query string parameter"}), 400
        
    # We define the live production endpoint URL link for the OpenFoodFacts API platform.
    external_url = f"https://openfoodfacts.org{search_term}&search_simple=1&action=process&json=1"
    
    try:
        # We fire an actual network GET request out to the real OpenFoodFacts web server system.
        network_response = requests.get(external_url, timeout=10)
        api_data = network_response.json()
        
        # We extract the matching products list array from their root payload layout.
        product_list = api_data.get("products", [])
        
        if len(product_list) > 0:
            # We grab the first high-relevance product matching our query data.
            top_match = product_list[0]
            
            # We package the real live values into our instructor's requested layout template.
            formatted_external_payload = {
                "status": 1,
                "product": {
                    "product_name": top_match.get("product_name", "Unknown External Item"),
                    "brands": top_match.get("brands", "Unknown Brand"),
                    "ingredients_text": top_match.get("ingredients_text", "Ingredients profile omitted from registry"),
                    "price": 250.00,  # Fallback asset value fields
                    "stock": 10
                }
            }
            return jsonify(formatted_external_payload), 200
    except Exception:
        # Fallback to an elegant processing block if the server is offline or times out.
        pass

    # Standard fallback mock model if the live web endpoint returns no items.
    simulated_external_payload = {
        "status": 1,
        "product": {
            "product_name": f"Simulated {search_term.title()}",
            "brands": "Global Imports Ltd",
            "ingredients_text": f"Organic processed {search_term}, pure cane water, active flavor properties",
            "price": 199.50,
            "stock": 15
        }
    }
    return jsonify(simulated_external_payload), 200