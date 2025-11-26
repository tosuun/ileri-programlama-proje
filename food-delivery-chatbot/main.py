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
        'track.order - context: ongoing-tracking': track_order
    }
    
    if intent in intent_handler_dict:
        return intent_handler_dict[intent](parameters, session_id)
    else:
        return JSONResponse(content={
            "fulfillmentText": "Üzgünüm, bunu anlayamadım. Lütfen tekrar dener misiniz?"
        })

def add_to_order(parameters: dict, session_id: str):
    food_items = parameters["food-item"]
    quantities = parameters["number"]
    
    if len(food_items) != len(quantities):
        fulfillment_text = "Üzgünüm, anlayamadım. Lütfen yiyecekleri ve miktarlarını net bir şekilde belirtir misiniz?"
    else:
        new_food_dict = dict(zip(food_items, quantities))
        
        if session_id in inprogress_orders:
            current_food_dict = inprogress_orders[session_id]
            current_food_dict.update(new_food_dict)
            inprogress_orders[session_id] = current_food_dict
        else:
            inprogress_orders[session_id] = new_food_dict
            
        order_str = generic_helper.get_str_from_food_dict(inprogress_orders[session_id])
        fulfillment_text = f"Şu ana kadar siparişinizde şunlar var: {order_str}. Başka bir arzunuz var mı?"
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def remove_from_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders:
        return JSONResponse(content={
            "fulfillmentText": "Siparişinizi bulmakta sorun yaşıyorum. Üzgünüm! Lütfen yeni bir sipariş oluşturun."
        })
        
    food_items = parameters["food-item"]
    current_food_dict = inprogress_orders[session_id]
    removed_items = []
    no_such_items = []
    
    for item in food_items:
        if item in current_food_dict:
            removed_items.append(item)
            del current_food_dict[item]
        else:
            no_such_items.append(item)
            
    if len(removed_items) > 0:
        fulfillment_text = f"{', '.join(removed_items)} siparişinizden çıkarıldı!"
    
    if len(no_such_items) > 0:
        fulfillment_text = f" Mevcut siparişinizde şunlar bulunmuyor: {', '.join(no_such_items)}."
        
    if len(current_food_dict.keys()) == 0:
        fulfillment_text += " Siparişiniz şu an boş!"
    else:
        order_str = generic_helper.get_str_from_food_dict(current_food_dict)
        fulfillment_text += f" Siparişinizde kalanlar: {order_str}"
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

def complete_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders:
        fulfillment_text = "Siparişinizi bulmakta sorun yaşıyorum. Üzgünüm! Lütfen yeni bir sipariş oluşturun."
    else:
        order = inprogress_orders[session_id]
        order_id = save_to_db(order)
        if order_id == -1:
            fulfillment_text = "Üzgünüm, bir hata nedeniyle siparişinizi işleyemedik. Lütfen daha sonra tekrar deneyin."
        else:
            order_total = db_helper.get_total_order_price(order_id)
            fulfillment_text = f"Harika. Siparişiniz alındı. Sipariş Numaranız: # {order_id}. Toplam tutar: {order_total} TL. Ödemeyi teslimat sırasında yapabilirsiniz!"
            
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
    order_id = int(parameters['order_id'])
    order_status = db_helper.get_order_status(order_id)
    
    if order_status:
        fulfillment_text = f"Sipariş durumu (Sipariş No: {order_id}): {order_status}"
    else:
        fulfillment_text = f"{order_id} numaralı sipariş bulunamadı."
        
    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })
