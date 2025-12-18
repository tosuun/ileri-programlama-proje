from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import db_helper
import generic_helper
import bot_handler

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

inprogress_orders = {}
commands = bot_handler.load_commands()

@app.get("/orders")
async def get_orders():
    return db_helper.get_all_orders()

@app.post("/update_status")
async def update_status(request: Request):
    payload = await request.json()
    order_id = payload.get("order_id")
    status = payload.get("status")
    db_helper.update_order_status(order_id, status)
    return {"status": "success"}

@app.post("/delete_order")
async def delete_order_api(request: Request):
    payload = await request.json()
    order_id = payload.get("order_id")
    db_helper.delete_order(order_id)
    return {"status": "success"}

@app.post("/")
async def handle_request(request: Request):
    # Retrieve the JSON data from the request
    payload = await request.json()

    # Extract the necessary information from the payload
    # based on the structure of the WebhookRequest from Dialogflow
    intent = payload['queryResult']['intent']['displayName']
    parameters = payload['queryResult']['parameters']
    output_contexts = payload['queryResult']['outputContexts']
    query_text = payload['queryResult'].get('queryText', '')
    
    session_id = generic_helper.extract_session_id(output_contexts[0]['name'])

    print(f"DEBUG: Received Intent: '{intent}'")
    print(f"DEBUG: Received Parameters: {parameters}")

    # First, check if it matches any dynamic command
    command_response = bot_handler.process_message(query_text, commands)
    if command_response:
        return JSONResponse(content={
            "fulfillmentText": command_response
        })

    intent_handler_dict = {
        'order.add - context: ongoing-order': add_to_order,
        'order.remove - context: ongoing-order': remove_from_order,
        'order.complete - context: ongoing-order': complete_order,
        'track.order - context: ongoing-tracking': track_order,
        'menu.show': show_menu,
        'price.check': check_price
    }
    
    if intent in intent_handler_dict:
        return intent_handler_dict[intent](parameters, session_id)
    else:
        return JSONResponse(content={
            "fulfillmentText": "Üzgünüm, bunu anlayamadım. Lütfen tekrar dener misiniz?"
        })

def show_menu(parameters: dict, session_id: str):
    menu_str = db_helper.get_menu()
    if menu_str:
        fulfillment_text = f"İşte menümüz: {menu_str}. Neden güzel bir İskender ile başlamıyoruz?"
    else:
        fulfillment_text = "Menüyü şu an görüntüleyemiyorum."

    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def check_price(parameters: dict, session_id: str):
    food_items = parameters.get("food-item", [])
    if not food_items:
        return JSONResponse(content={
            "fulfillmentText": "Hangi yemeğin fiyatını öğrenmek istiyorsunuz?"
        })
        
    if isinstance(food_items, str):
        food_items = [food_items]
        
    response_parts = []
    for item in food_items:
        price = db_helper.get_price(item)
        if price:
            response_parts.append(f"{item}: {int(price)} TL")
        else:
            response_parts.append(f"{item} menümüzde bulunmuyor.")
            
    fulfillment_text = ", ".join(response_parts)
            
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def add_to_order(parameters: dict, session_id: str):
    food_items = parameters.get("food-item", [])
    quantities = parameters.get("number", [])

    if not isinstance(food_items, list):
        food_items = [food_items]
    if not isinstance(quantities, list):
        quantities = [quantities]
        
    # Eger miktar belirtilmemisse varsayilan olarak 1 alalim
    if len(quantities) < len(food_items):
        quantities.extend([1] * (len(food_items) - len(quantities)))

    new_food_dict = {}
    
    # Fuzzy Matching Logic
    for item, qty in zip(food_items, quantities):
        # Try to find the exact or closest match
        real_name = db_helper.get_closest_food_name(item)
        if real_name:
            new_food_dict[real_name] = qty
        else:
            # If even fuzzy matching fails, maybe log it or ignore
            # For now, we will add it as is (or ignore, but here we add it contextually)
            # A better approach contextually is to skip or ask clarification,
            # but for this specific flow let's trust the input if no match found 
            # OR better: don't add nonsense.
            pass

    if not new_food_dict:
        return JSONResponse(content={
            "fulfillmentText": "Ne yemek istediğinizi tam anlayamadım. Menümüzde Lahmacun, Kebap, İskender var. Hangisinden istersiniz?"
        })

    if session_id in inprogress_orders:
        current_food_dict = inprogress_orders[session_id]
        # Update logic needs to handle adding to existing qty
        for item, qty in new_food_dict.items():
            if item in current_food_dict:
                current_food_dict[item] += qty
            else:
                current_food_dict[item] = qty
        inprogress_orders[session_id] = current_food_dict
    else:
        inprogress_orders[session_id] = new_food_dict

    order_str = generic_helper.get_str_from_food_dict(inprogress_orders[session_id])
    
    # Smart Recommendation Logic
    recommendation = ""
    ordered_items_lower = [item.lower() for item in food_items]
    
    if any("kebap" in item for item in ordered_items_lower):
        recommendation = "Yanına buz gibi bir Şalgam Suyu veya Ayran ister misiniz?"
    elif any("lahmacun" in item for item in ordered_items_lower):
        recommendation = "Lahmacunun yanına bol köpüklü bir Ayran harika gider!"
    elif any("künefe" in item for item in ordered_items_lower):
        recommendation = "Tatlıdan sonra bir Çay ikram edelim mi?"
    elif any("iskender" in item for item in ordered_items_lower):
        recommendation = "İskenderin üzerine Künefe yemek adettendir, ekleyelim mi?"
    else:
        recommendation = "Başka bir arzunuz var mı?"

    fulfillment_text = f"Harika seçim! {order_str} siparişinize eklendi. {recommendation}"

    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def remove_from_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders:
        return JSONResponse(content={
            "fulfillmentText": "Siparişinizi bulamıyorum. Lütfen önce sipariş verin."
        })
        
    food_items = parameters.get("food-item", [])
    if not isinstance(food_items, list):
        food_items = [food_items]

    current_food_dict = inprogress_orders[session_id]
    removed_items = []
    
    for item in food_items:
        if item in current_food_dict:
            removed_items.append(item)
            del current_food_dict[item]
            
    if len(removed_items) > 0:
        fulfillment_text = f"{', '.join(removed_items)} siparişinizden çıkarıldı."
    else:
        fulfillment_text = "Bu ürün zaten siparişinizde yok."

    if len(current_food_dict.keys()) == 0:
        fulfillment_text += " Siparişiniz şu an boş!"
    else:
        order_str = generic_helper.get_str_from_food_dict(current_food_dict)
        fulfillment_text += f" Kalanlar: {order_str}"
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def complete_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders:
        fulfillment_text = "Henüz bir siparişiniz yok. 'Lahmacun istiyorum' diyerek başlayabilirsiniz."
    else:
        order = inprogress_orders[session_id]
        order_id = save_to_db(order)
        if order_id == -1:
            fulfillment_text = "Sistemsel bir hata oluştu, lütfen garsonu çağırın."
        else:
            order_total = db_helper.get_total_order_price(order_id)
            fulfillment_text = f"Siparişiniz alınmıştır! 🎉\n Sipariş No: {order_id}\n Toplam Tutar: {order_total} TL\n En kısa sürede kapınızda! Afiyet olsun."
            
        del inprogress_orders[session_id]
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def save_to_db(order: dict):
    # Calculate total price
    total_price = 0
    for item, quantity in order.items():
        price = db_helper.get_price(item)
        if price is None:
             # Handle error or skip
             price = 0
        total_price += price * quantity
        
    next_order_id = db_helper.insert_order(total_price, order)
    return next_order_id

def track_order(parameters: dict, session_id: str):
    # Parameter extraction fix
    order_id = parameters.get('order_id')
    if not order_id: 
         fulfillment_text = "Sipariş numarasını anlayamadım. Lütfen tekrar eder misiniz?"
    else:
        order_status = db_helper.get_order_status(int(order_id))
        if order_status:
            fulfillment_text = f"Sipariş durumu (No: {int(order_id)}): {order_status}"
        else:
            fulfillment_text = f"{int(order_id)} numaralı bir sipariş bulamadım."
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })
